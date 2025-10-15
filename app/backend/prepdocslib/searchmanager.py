import asyncio
import logging
import os
from typing import Optional, Dict, Any

from azure.search.documents.indexes.models import (
    AIServicesVisionParameters,
    AIServicesVisionVectorizer,
    AzureOpenAIVectorizer,
    AzureOpenAIVectorizerParameters,
    BinaryQuantizationCompression,
    HnswAlgorithmConfiguration,
    HnswParameters,
    KnowledgeAgent,
    KnowledgeAgentAzureOpenAIModel,
    KnowledgeAgentRequestLimits,
    KnowledgeSourceReference,
    RescoringOptions,
    SearchableField,
    SearchField,
    SearchFieldDataType,
    SearchIndex,
    SearchIndexKnowledgeSource,
    SearchIndexKnowledgeSourceParameters,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch,
    SimpleField,
    VectorSearch,
    VectorSearchAlgorithmConfiguration,
    VectorSearchCompression,
    VectorSearchCompressionRescoreStorageMethod,
    VectorSearchProfile,
    VectorSearchVectorizer,
)

from .blobmanager import BlobManager
from .embeddings import AzureOpenAIEmbeddingService, OpenAIEmbeddings
from .listfilestrategy import File
from .strategy import SearchInfo
from .textsplitter import Chunk

logger = logging.getLogger("scripts")


class Section:
    """
    A section of a page that is stored in a search service. These sections are used as context by Azure OpenAI service
    """

    def __init__(self, chunk: Chunk, content: File, category: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
        self.chunk = chunk  # content comes from here
        self.content = content  # sourcepage and sourcefile come from here
        self.category = category
        self.metadata = metadata or {}  # Additional metadata from XML or other sources
        # this also needs images which will become the images field


class SearchManager:
    """
    Class to manage a search service. It can create indexes, and update or remove sections stored in these indexes
    To learn more, please visit https://learn.microsoft.com/azure/search/search-what-is-azure-search
    """

    def __init__(
        self,
        search_info: SearchInfo,
        search_analyzer_name: Optional[str] = None,
        use_acls: bool = False,
        use_int_vectorization: bool = False,
        embeddings: Optional[OpenAIEmbeddings] = None,
        field_name_embedding: Optional[str] = None,
        search_images: bool = False,
    ):
        self.search_info = search_info
        self.search_analyzer_name = search_analyzer_name
        self.use_acls = use_acls
        self.use_int_vectorization = use_int_vectorization
        self.embeddings = embeddings
        self.embedding_dimensions = self.embeddings.open_ai_dimensions if self.embeddings else None
        self.field_name_embedding = field_name_embedding
        self.search_images = search_images

    async def create_index(self):
        logger.info("Checking whether search index %s exists...", self.search_info.index_name)

        async with self.search_info.create_search_index_client() as search_index_client:
            embedding_field = None
            images_field = None
            text_vector_search_profile = None
            text_vector_algorithm = None
            text_vector_compression = None
            image_vector_search_profile = None
            image_vector_algorithm = None

            if self.embeddings:
                if self.embedding_dimensions is None:
                    raise ValueError(
                        "Embedding dimensions must be set in order to add an embedding field to the search index"
                    )
                if self.field_name_embedding is None:
                    raise ValueError(
                        "Embedding field must be set in order to add an embedding field to the search index"
                    )

                text_vectorizer = None
                if isinstance(self.embeddings, AzureOpenAIEmbeddingService):
                    text_vectorizer = AzureOpenAIVectorizer(
                        vectorizer_name=f"{self.embeddings.open_ai_model_name}-vectorizer",
                        parameters=AzureOpenAIVectorizerParameters(
                            resource_url=self.embeddings.open_ai_endpoint,
                            deployment_name=self.embeddings.open_ai_deployment,
                            model_name=self.embeddings.open_ai_model_name,
                        ),
                    )

                text_vector_algorithm = HnswAlgorithmConfiguration(
                    name="hnsw_config",
                    parameters=HnswParameters(metric="cosine"),
                )
                text_vector_compression = BinaryQuantizationCompression(
                    compression_name=f"{self.field_name_embedding}-compression",
                    truncation_dimension=1024,  # should this be a parameter? maybe not yet?
                    rescoring_options=RescoringOptions(
                        enable_rescoring=True,
                        default_oversampling=10,
                        rescore_storage_method=VectorSearchCompressionRescoreStorageMethod.PRESERVE_ORIGINALS,
                    ),
                    # Explicitly set deprecated parameters to None
                    rerank_with_original_vectors=None,
                    default_oversampling=None,
                )
                text_vector_search_profile = VectorSearchProfile(
                    name=f"{self.field_name_embedding}-profile",
                    algorithm_configuration_name=text_vector_algorithm.name,
                    compression_name=text_vector_compression.compression_name,
                    **({"vectorizer_name": text_vectorizer.vectorizer_name if text_vectorizer else None}),
                )

                embedding_field = SearchField(
                    name=self.field_name_embedding,
                    type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                    hidden=False,
                    searchable=True,
                    filterable=False,
                    sortable=False,
                    facetable=False,
                    vector_search_dimensions=self.embedding_dimensions,
                    vector_search_profile_name=f"{self.field_name_embedding}-profile",
                    stored=True,
                )

            if self.search_images:
                if not self.search_info.azure_vision_endpoint:
                    raise ValueError("Azure AI Vision endpoint must be provided to use image embeddings")
                image_vector_algorithm = HnswAlgorithmConfiguration(
                    name="images_hnsw_config",
                    parameters=HnswParameters(metric="cosine"),
                )

                # Create the AI Vision vectorizer for image embeddings
                image_vectorizer = AIServicesVisionVectorizer(
                    vectorizer_name="images-vision-vectorizer",
                    ai_services_vision_parameters=AIServicesVisionParameters(
                        resource_uri=self.search_info.azure_vision_endpoint,
                        model_version="2023-04-15",
                    ),
                )

                image_vector_search_profile = VectorSearchProfile(
                    name="images_embedding_profile",
                    algorithm_configuration_name=image_vector_algorithm.name,
                    vectorizer_name=image_vectorizer.vectorizer_name,
                )
                images_field = SearchField(
                    name="images",
                    type=SearchFieldDataType.Collection(SearchFieldDataType.ComplexType),
                    fields=[
                        SearchField(
                            name="embedding",
                            type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                            searchable=True,
                            stored=False,
                            vector_search_dimensions=1024,
                            vector_search_profile_name=image_vector_search_profile.name,
                        ),
                        SearchField(
                            name="url",
                            type=SearchFieldDataType.String,
                            searchable=False,
                            filterable=True,
                            sortable=False,
                            facetable=True,
                        ),
                        SearchField(
                            name="description",
                            type=SearchFieldDataType.String,
                            searchable=True,
                            filterable=False,
                            sortable=False,
                            facetable=False,
                        ),
                        SearchField(
                            name="boundingbox",
                            type=SearchFieldDataType.Collection(SearchFieldDataType.Double),
                            searchable=False,
                            filterable=False,
                            sortable=False,
                            facetable=False,
                        ),
                    ],
                )

            if self.search_info.index_name not in [name async for name in search_index_client.list_index_names()]:
                logger.info("Creating new search index %s", self.search_info.index_name)
                # Minimal schema with only essential fields
                fields = [
                    (
                        SimpleField(name="id", type="Edm.String", key=True)
                        if not self.use_int_vectorization
                        else SearchField(
                            name="id",
                            type="Edm.String",
                            key=True,
                            sortable=True,
                            filterable=True,
                            facetable=True,
                            analyzer_name="keyword",
                        )
                    ),
                    SearchableField(
                        name="content",
                        type="Edm.String",
                        analyzer_name=self.search_analyzer_name,
                    ),
                    SimpleField(
                        name="category",
                        type="Edm.String",
                        filterable=True,
                        facetable=True,
                    ),
                    SimpleField(
                        name="sourcepage",
                        type="Edm.String",
                        filterable=True,
                        facetable=True,
                    ),
                    SimpleField(
                        name="sourcefile",
                        type="Edm.String",
                        filterable=True,
                        facetable=True,
                    ),
                    SimpleField(
                        name="storageUrl",
                        type="Edm.String",
                        filterable=True,
                        facetable=False,
                    ),
                    SimpleField(
                        name="title",
                        type="Edm.String",
                        filterable=True,
                        facetable=True,
                    ),
                    SimpleField(
                        name="searchTitle",
                        type="Edm.String",
                        filterable=True,
                        facetable=True,
                    ),
                    # Common auxiliary metadata the user expects
                    SimpleField(name="fileName", type="Edm.String", filterable=True, facetable=True),
                    SimpleField(name="pubDate", type="Edm.String", filterable=True, facetable=True),
                    # Note: user expects keyWords (camel)
                    SimpleField(
                        name="keyWords",
                        type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                        filterable=True,
                        facetable=True,
                    ),
                    SimpleField(
                        name="urlPdf",
                        type="Edm.String",
                        filterable=True,
                        facetable=False,
                    ),
                    # abstract removed; we store summary text in searchTitle
                    # Removed duplicate "keywords" field
                    SimpleField(name="docAuthor", type="Edm.String", filterable=True, facetable=True),
                    SimpleField(name="document_id", type="Edm.String", filterable=True, facetable=True),
                    SimpleField(name="cfr_title", type="Edm.Int32", filterable=True, facetable=True),
                    SimpleField(name="cfr_part", type="Edm.Int32", filterable=True, facetable=True),
                    SimpleField(name="last_updated", type="Edm.String", filterable=True, facetable=True),
                    # removed status per requirement
                    SimpleField(name="version_number", type="Edm.String", filterable=True, facetable=True),
                    SimpleField(name="file_size_bytes", type="Edm.Int64", filterable=True, facetable=True),
                    SimpleField(name="chapterTitle", type="Edm.String", filterable=True, facetable=True),
                    SimpleField(name="chapterHeading", type="Edm.String", filterable=True, facetable=True),
                    # Optional client id placeholder
                    SimpleField(name="client_id", type="Edm.String", filterable=True, facetable=True),
                ]
                if self.use_acls:
                    fields.append(
                        SimpleField(
                            name="oids",
                            type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                            filterable=True,
                        )
                    )
                    fields.append(
                        SimpleField(
                            name="groups",
                            type=SearchFieldDataType.Collection(SearchFieldDataType.String),
                            filterable=True,
                        )
                    )

                if self.use_int_vectorization:
                    logger.info("Including parent_id field for integrated vectorization support in new index")
                    fields.append(SearchableField(name="parent_id", type="Edm.String", filterable=True))

                vectorizers: list[VectorSearchVectorizer] = []
                vector_search_profiles = []
                vector_algorithms: list[VectorSearchAlgorithmConfiguration] = []
                vector_compressions: list[VectorSearchCompression] = []
                if embedding_field:
                    logger.info("Including %s field for text vectors in new index", embedding_field.name)
                    fields.append(embedding_field)
                    if text_vectorizer is not None:
                        vectorizers.append(text_vectorizer)
                    if (
                        text_vector_search_profile is None
                        or text_vector_algorithm is None
                        or text_vector_compression is None
                    ):
                        raise ValueError("Text vector search profile, algorithm and compression must be set")
                    vector_search_profiles.append(text_vector_search_profile)
                    vector_algorithms.append(text_vector_algorithm)
                    vector_compressions.append(text_vector_compression)

                if images_field:
                    logger.info("Including %s field for image descriptions and vectors in new index", images_field.name)
                    fields.append(images_field)
                    if image_vector_search_profile is None or image_vector_algorithm is None:
                        raise ValueError("Image search profile and algorithm must be set")
                    vector_search_profiles.append(image_vector_search_profile)
                    vector_algorithms.append(image_vector_algorithm)
                    # Add image vectorizer to vectorizers list
                    vectorizers.append(image_vectorizer)

                index = SearchIndex(
                    name=self.search_info.index_name,
                    fields=fields,
                    semantic_search=SemanticSearch(
                        default_configuration_name="default",
                        configurations=[
                            SemanticConfiguration(
                                name="default",
                                prioritized_fields=SemanticPrioritizedFields(
                                    title_field=SemanticField(field_name="sourcepage"),
                                    content_fields=[SemanticField(field_name="content")],
                                ),
                            )
                        ],
                    ),
                    vector_search=VectorSearch(
                        profiles=vector_search_profiles,
                        algorithms=vector_algorithms,
                        compressions=vector_compressions,
                        vectorizers=vectorizers,
                    ),
                )

                await search_index_client.create_index(index)
            else:
                logger.info("Search index %s already exists", self.search_info.index_name)
                existing_index = await search_index_client.get_index(self.search_info.index_name)
                if not any(field.name == "storageUrl" for field in existing_index.fields):
                    logger.info("Adding storageUrl field to index %s", self.search_info.index_name)
                    existing_index.fields.append(
                        SimpleField(
                            name="storageUrl",
                            type="Edm.String",
                            filterable=True,
                            facetable=False,
                        ),
                    )
                    await search_index_client.create_or_update_index(existing_index)

                if embedding_field and not any(
                    field.name == self.field_name_embedding for field in existing_index.fields
                ):
                    logger.info("Adding %s field for text embeddings", self.field_name_embedding)
                    embedding_field.stored = True
                    existing_index.fields.append(embedding_field)
                    if existing_index.vector_search is None:
                        raise ValueError("Vector search is not enabled for the existing index")
                    if text_vectorizer is not None:
                        if existing_index.vector_search.vectorizers is None:
                            existing_index.vector_search.vectorizers = []
                        existing_index.vector_search.vectorizers.append(text_vectorizer)
                    if (
                        text_vector_search_profile is None
                        or text_vector_algorithm is None
                        or text_vector_compression is None
                    ):
                        raise ValueError("Text vector search profile, algorithm and compression must be set")
                    if existing_index.vector_search.profiles is None:
                        existing_index.vector_search.profiles = []
                    existing_index.vector_search.profiles.append(text_vector_search_profile)
                    if existing_index.vector_search.algorithms is None:
                        existing_index.vector_search.algorithms = []
                    # existing_index.vector_search.algorithms.append(text_vector_algorithm)
                    if existing_index.vector_search.compressions is None:
                        existing_index.vector_search.compressions = []
                    existing_index.vector_search.compressions.append(text_vector_compression)
                    await search_index_client.create_or_update_index(existing_index)

                if (
                    images_field
                    and images_field.fields
                    and not any(field.name == "images" for field in existing_index.fields)
                ):
                    logger.info("Adding %s field for image embeddings", images_field.name)
                    images_field.fields[0].stored = True
                    existing_index.fields.append(images_field)
                    if image_vector_search_profile is None or image_vector_algorithm is None:
                        raise ValueError("Image vector search profile and algorithm must be set")
                    if existing_index.vector_search is None:
                        raise ValueError("Image vector search is not enabled for the existing index")
                    if existing_index.vector_search.profiles is None:
                        existing_index.vector_search.profiles = []
                    existing_index.vector_search.profiles.append(image_vector_search_profile)
                    if existing_index.vector_search.algorithms is None:
                        existing_index.vector_search.algorithms = []
                    existing_index.vector_search.algorithms.append(image_vector_algorithm)
                    if existing_index.vector_search.vectorizers is None:
                        existing_index.vector_search.vectorizers = []
                    existing_index.vector_search.vectorizers.append(image_vectorizer)
                    await search_index_client.create_or_update_index(existing_index)

                if existing_index.semantic_search:
                    if not existing_index.semantic_search.default_configuration_name:
                        logger.info("Adding default semantic configuration to index %s", self.search_info.index_name)
                        existing_index.semantic_search.default_configuration_name = "default"

                    if existing_index.semantic_search.configurations:
                        existing_semantic_config = existing_index.semantic_search.configurations[0]
                        if (
                            existing_semantic_config.prioritized_fields
                            and existing_semantic_config.prioritized_fields.title_field
                            and not existing_semantic_config.prioritized_fields.title_field.field_name == "sourcepage"
                        ):
                            logger.info("Updating semantic configuration for index %s", self.search_info.index_name)
                            existing_semantic_config.prioritized_fields.title_field = SemanticField(
                                field_name="sourcepage"
                            )

                if existing_index.vector_search is not None and (
                    existing_index.vector_search.vectorizers is None
                    or len(existing_index.vector_search.vectorizers) == 0
                ):
                    if self.embeddings is not None and isinstance(self.embeddings, AzureOpenAIEmbeddingService):
                        logger.info("Adding vectorizer to search index %s", self.search_info.index_name)
                        existing_index.vector_search.vectorizers = [
                            AzureOpenAIVectorizer(
                                vectorizer_name=f"{self.search_info.index_name}-vectorizer",
                                parameters=AzureOpenAIVectorizerParameters(
                                    resource_url=self.embeddings.open_ai_endpoint,
                                    deployment_name=self.embeddings.open_ai_deployment,
                                    model_name=self.embeddings.open_ai_model_name,
                                ),
                            )
                        ]
                        await search_index_client.create_or_update_index(existing_index)

                    else:
                        logger.info(
                            "Can't add vectorizer to search index %s since no Azure OpenAI embeddings service is defined",
                            self.search_info,
                        )

        if self.search_info.use_agentic_retrieval and self.search_info.agent_name:
            await self.create_agent()

    async def create_agent(self):
        if self.search_info.agent_name:
            logger.info(f"Creating search agent named {self.search_info.agent_name}")

            field_names = ["id", "sourcepage", "sourcefile", "content", "category"]
            if self.use_acls:
                field_names.extend(["oids", "groups"])
            if self.search_images:
                field_names.append("images/url")
            async with self.search_info.create_search_index_client() as search_index_client:
                knowledge_source = SearchIndexKnowledgeSource(
                    name=self.search_info.index_name,  # Use the same name for convenience
                    description="Default knowledge source using the main search index",
                    search_index_parameters=SearchIndexKnowledgeSourceParameters(
                        search_index_name=self.search_info.index_name,
                        source_data_select=",".join(field_names),
                    ),
                )
                await search_index_client.create_or_update_knowledge_source(
                    knowledge_source=knowledge_source, api_version="2025-08-01-preview"
                )
                await search_index_client.create_or_update_agent(
                    agent=KnowledgeAgent(
                        name=self.search_info.agent_name,
                        knowledge_sources=[
                            KnowledgeSourceReference(
                                name=knowledge_source.name, include_references=True, include_reference_source_data=True
                            )
                        ],
                        models=[
                            KnowledgeAgentAzureOpenAIModel(
                                azure_open_ai_parameters=AzureOpenAIVectorizerParameters(
                                    resource_url=self.search_info.azure_openai_endpoint,
                                    deployment_name=self.search_info.azure_openai_searchagent_deployment,
                                    model_name=self.search_info.azure_openai_searchagent_model,
                                )
                            )
                        ],
                        request_limits=KnowledgeAgentRequestLimits(
                            max_output_size=self.search_info.agent_max_output_tokens
                        ),
                    )
                )

            logger.info("Agent %s created successfully", self.search_info.agent_name)

    async def update_content(self, sections: list[Section], url: Optional[str] = None):
        MAX_BATCH_SIZE = 1000
        section_batches = [sections[i : i + MAX_BATCH_SIZE] for i in range(0, len(sections), MAX_BATCH_SIZE)]

        async with self.search_info.create_search_client() as search_client:
            for batch_index, batch in enumerate(section_batches):
                documents = []
                for section_index, section in enumerate(batch):
                    image_fields = {}
                    if self.search_images:
                        image_fields = {
                            "images": [
                                {
                                    "url": image.url,
                                    "description": image.description,
                                    "boundingbox": image.bbox,
                                    "embedding": image.embedding,
                                }
                                for image in section.chunk.images
                            ]
                        }
                    # Only send minimal mandatory fields (handled below) and
                    # a dynamic subset of metadata coming from JSON (and abstract/keywords).
                    # Build a supported set matching the index schema, but only include
                    # keys that are actually present in this section's metadata.
                    # Only include fields that exist in the minimal schema
                    supported_fields = {
                        "title",
                        "searchTitle",
                        "urlPdf",
                        "keyWords",
                        "category",
                        "fileName",
                        "pubDate",
                        "docAuthor",
                        "document_id",
                        "cfr_title",
                        "cfr_part",
                        "last_updated",
                        "version_number",
                        "file_size_bytes",
                        "chapterTitle",
                        "chapterHeading",
                        "client_id",
                    }
                    metadata_source = section.metadata or {}

                    # Normalize/derive some fields from common variants
                    normalized: Dict[str, Any] = {}
                    # Title defaults to filename if missing
                    normalized["title"] = (
                        metadata_source.get("title")
                        or metadata_source.get("document_name")
                        or section.content.filename()
                    )
                    # searchTitle: prefer abstract then provided searchTitle then title
                    normalized["searchTitle"] = (
                        metadata_source.get("searchTitle")
                        or metadata_source.get("abstract")
                        or normalized["title"]
                    )
                    # urlPdf from urlPdf/pdf_path
                    normalized["urlPdf"] = metadata_source.get("urlPdf") or metadata_source.get("pdf_path")
                    # keywords casing
                    kws = metadata_source.get("keyWords") or metadata_source.get("keywords")
                    if isinstance(kws, list):
                        normalized["keyWords"] = kws
                    # author name variants
                    normalized["docAuthor"] = metadata_source.get("docAuthor") or metadata_source.get("author_org") or metadata_source.get("author")
                    # file name
                    normalized["fileName"] = metadata_source.get("fileName") or section.content.filename()
                    # publication date: prefer dateIssued/effective_date
                    normalized["pubDate"] = metadata_source.get("pubDate") or metadata_source.get("dateIssued") or metadata_source.get("effective_date")
                    # document id
                    normalized["document_id"] = metadata_source.get("document_id") or metadata_source.get("id")
                    # category from metadata or from section
                    normalized["category"] = metadata_source.get("category") or section.category
                    # CFR fields
                    if metadata_source.get("cfr_title") is not None:
                        normalized["cfr_title"] = metadata_source.get("cfr_title")
                    if metadata_source.get("cfr_part") is not None:
                        normalized["cfr_part"] = metadata_source.get("cfr_part")
                    # last_updated from ecfr meta or generated_at
                    normalized["last_updated"] = (
                        metadata_source.get("last_updated")
                        or metadata_source.get("ecfr_up_to_date_as_of")
                        or metadata_source.get("generated_at")
                    )
                    # chapter fields from either camelCase or snake_case
                    normalized["chapterTitle"] = metadata_source.get("chapterTitle") or metadata_source.get("chapter_title")
                    normalized["chapterHeading"] = metadata_source.get("chapterHeading") or metadata_source.get("chapter_heading")
                    # Pass-through optional values if present
                    for k in (
                        "version_number",
                        "file_size_bytes",
                        "client_id",
                    ):
                        if metadata_source.get(k) is not None:
                            normalized[k] = metadata_source.get(k)

                    # Filter to supported fields but keep normalized values
                    dynamic_allowed = set(supported_fields).intersection(set(normalized.keys()))
                    safe_metadata = {k: normalized[k] for k in dynamic_allowed if normalized.get(k) is not None}

                    document = {
                        "id": f"{section.content.filename_to_id()}-page-{section_index + batch_index * MAX_BATCH_SIZE}",
                        "content": section.chunk.text,
                        "sourcepage": BlobManager.sourcepage_from_file_page(
                            filename=section.content.filename(), page=section.chunk.page_num
                        ),
                        "sourcefile": section.content.filename(),
                        **image_fields,
                        **section.content.acls,
                        **safe_metadata,  # Include metadata filtered to schema-defined fields
                    }
                    documents.append(document)
                if url:
                    for document in documents:
                        document["storageUrl"] = url
                if self.embeddings:
                    if self.field_name_embedding is None:
                        raise ValueError("Embedding field name must be set")
                    embeddings = await self.embeddings.create_embeddings(
                        texts=[section.chunk.text for section in batch]
                    )
                    for i, document in enumerate(documents):
                        document[self.field_name_embedding] = embeddings[i]
                logger.info(
                    "Uploading batch %d with %d sections to search index '%s'",
                    batch_index + 1,
                    len(documents),
                    self.search_info.index_name,
                )
                await search_client.upload_documents(documents)

    async def remove_content(self, path: Optional[str] = None, only_oid: Optional[str] = None):
        logger.info(
            "Removing sections from '{%s or '<all>'}' from search index '%s'", path, self.search_info.index_name
        )
        async with self.search_info.create_search_client() as search_client:
            while True:
                filter = None
                if path is not None:
                    # Replace ' with '' to escape the single quote for the filter
                    # https://learn.microsoft.com/azure/search/query-odata-filter-orderby-syntax#escaping-special-characters-in-string-constants
                    path_for_filter = os.path.basename(path).replace("'", "''")
                    filter = f"sourcefile eq '{path_for_filter}'"
                max_results = 1000
                result = await search_client.search(
                    search_text="", filter=filter, top=max_results, include_total_count=True
                )
                result_count = await result.get_count()
                if result_count == 0:
                    break
                documents_to_remove = []
                async for document in result:
                    # If only_oid is set, only remove documents that have only this oid
                    if not only_oid or document.get("oids") == [only_oid]:
                        documents_to_remove.append({"id": document["id"]})
                if len(documents_to_remove) == 0:
                    if result_count < max_results:
                        break
                    else:
                        continue
                removed_docs = await search_client.delete_documents(documents_to_remove)
                logger.info("Removed %d sections from index", len(removed_docs))
                # It can take a few seconds for search results to reflect changes, so wait a bit
                await asyncio.sleep(2)
