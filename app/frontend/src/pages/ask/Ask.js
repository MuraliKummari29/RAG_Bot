"use strict";
var __assign = (this && this.__assign) || function () {
    __assign = Object.assign || function(t) {
        for (var s, i = 1, n = arguments.length; i < n; i++) {
            s = arguments[i];
            for (var p in s) if (Object.prototype.hasOwnProperty.call(s, p))
                t[p] = s[p];
        }
        return t;
    };
    return __assign.apply(this, arguments);
};
var __awaiter = (this && this.__awaiter) || function (thisArg, _arguments, P, generator) {
    function adopt(value) { return value instanceof P ? value : new P(function (resolve) { resolve(value); }); }
    return new (P || (P = Promise))(function (resolve, reject) {
        function fulfilled(value) { try { step(generator.next(value)); } catch (e) { reject(e); } }
        function rejected(value) { try { step(generator["throw"](value)); } catch (e) { reject(e); } }
        function step(result) { result.done ? resolve(result.value) : adopt(result.value).then(fulfilled, rejected); }
        step((generator = generator.apply(thisArg, _arguments || [])).next());
    });
};
var __generator = (this && this.__generator) || function (thisArg, body) {
    var _ = { label: 0, sent: function() { if (t[0] & 1) throw t[1]; return t[1]; }, trys: [], ops: [] }, f, y, t, g = Object.create((typeof Iterator === "function" ? Iterator : Object).prototype);
    return g.next = verb(0), g["throw"] = verb(1), g["return"] = verb(2), typeof Symbol === "function" && (g[Symbol.iterator] = function() { return this; }), g;
    function verb(n) { return function (v) { return step([n, v]); }; }
    function step(op) {
        if (f) throw new TypeError("Generator is already executing.");
        while (g && (g = 0, op[0] && (_ = 0)), _) try {
            if (f = 1, y && (t = op[0] & 2 ? y["return"] : op[0] ? y["throw"] || ((t = y["return"]) && t.call(y), 0) : y.next) && !(t = t.call(y, op[1])).done) return t;
            if (y = 0, t) op = [op[0] & 2, t.value];
            switch (op[0]) {
                case 0: case 1: t = op; break;
                case 4: _.label++; return { value: op[1], done: false };
                case 5: _.label++; y = op[1]; op = [0]; continue;
                case 7: op = _.ops.pop(); _.trys.pop(); continue;
                default:
                    if (!(t = _.trys, t = t.length > 0 && t[t.length - 1]) && (op[0] === 6 || op[0] === 2)) { _ = 0; continue; }
                    if (op[0] === 3 && (!t || (op[1] > t[0] && op[1] < t[3]))) { _.label = op[1]; break; }
                    if (op[0] === 6 && _.label < t[1]) { _.label = t[1]; t = op; break; }
                    if (t && _.label < t[2]) { _.label = t[2]; _.ops.push(op); break; }
                    if (t[2]) _.ops.pop();
                    _.trys.pop(); continue;
            }
            op = body.call(thisArg, _);
        } catch (e) { op = [6, e]; y = 0; } finally { f = t = 0; }
        if (op[0] & 5) throw op[1]; return { value: op[0] ? op[1] : void 0, done: true };
    }
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.Component = Component;
var react_1 = require("react");
var react_i18next_1 = require("react-i18next");
var react_helmet_async_1 = require("react-helmet-async");
var react_2 = require("@fluentui/react");
var Ask_module_css_1 = require("./Ask.module.css");
var api_1 = require("../../api");
var Answer_1 = require("../../components/Answer");
var QuestionInput_1 = require("../../components/QuestionInput");
var Example_1 = require("../../components/Example");
var AnalysisPanel_1 = require("../../components/AnalysisPanel");
var SettingsButton_1 = require("../../components/SettingsButton/SettingsButton");
var authConfig_1 = require("../../authConfig");
var UploadFile_1 = require("../../components/UploadFile");
var Settings_1 = require("../../components/Settings/Settings");
var msal_react_1 = require("@azure/msal-react");
var TokenClaimsDisplay_1 = require("../../components/TokenClaimsDisplay");
var loginContext_1 = require("../../loginContext");
var LanguagePicker_1 = require("../../i18n/LanguagePicker");
function Component() {
    var _this = this;
    var _a = (0, react_1.useState)(false), isConfigPanelOpen = _a[0], setIsConfigPanelOpen = _a[1];
    var _b = (0, react_1.useState)(""), promptTemplate = _b[0], setPromptTemplate = _b[1];
    var _c = (0, react_1.useState)(""), promptTemplatePrefix = _c[0], setPromptTemplatePrefix = _c[1];
    var _d = (0, react_1.useState)(""), promptTemplateSuffix = _d[0], setPromptTemplateSuffix = _d[1];
    var _e = (0, react_1.useState)(0.3), temperature = _e[0], setTemperature = _e[1];
    var _f = (0, react_1.useState)(null), seed = _f[0], setSeed = _f[1];
    var _g = (0, react_1.useState)(0), minimumRerankerScore = _g[0], setMinimumRerankerScore = _g[1];
    var _h = (0, react_1.useState)(0), minimumSearchScore = _h[0], setMinimumSearchScore = _h[1];
    var _j = (0, react_1.useState)(api_1.RetrievalMode.Hybrid), retrievalMode = _j[0], setRetrievalMode = _j[1];
    var _k = (0, react_1.useState)(3), retrieveCount = _k[0], setRetrieveCount = _k[1];
    var _l = (0, react_1.useState)("interleaved"), resultsMergeStrategy = _l[0], setResultsMergeStrategy = _l[1];
    var _m = (0, react_1.useState)(true), useSemanticRanker = _m[0], setUseSemanticRanker = _m[1];
    var _o = (0, react_1.useState)(false), useSemanticCaptions = _o[0], setUseSemanticCaptions = _o[1];
    var _p = (0, react_1.useState)(false), useQueryRewriting = _p[0], setUseQueryRewriting = _p[1];
    var _q = (0, react_1.useState)(""), reasoningEffort = _q[0], setReasoningEffort = _q[1];
    var _r = (0, react_1.useState)(true), sendTextSources = _r[0], setSendTextSources = _r[1];
    var _s = (0, react_1.useState)(false), sendImageSources = _s[0], setSendImageSources = _s[1];
    var _t = (0, react_1.useState)(""), includeCategory = _t[0], setIncludeCategory = _t[1];
    var _u = (0, react_1.useState)(""), excludeCategory = _u[0], setExcludeCategory = _u[1];
    var _v = (0, react_1.useState)(""), question = _v[0], setQuestion = _v[1];
    var _w = (0, react_1.useState)(true), searchTextEmbeddings = _w[0], setSearchTextEmbeddings = _w[1];
    var _x = (0, react_1.useState)(false), searchImageEmbeddings = _x[0], setSearchImageEmbeddings = _x[1];
    var _y = (0, react_1.useState)(false), useOidSecurityFilter = _y[0], setUseOidSecurityFilter = _y[1];
    var _z = (0, react_1.useState)(false), useGroupsSecurityFilter = _z[0], setUseGroupsSecurityFilter = _z[1];
    var _0 = (0, react_1.useState)(false), showMultimodalOptions = _0[0], setShowMultimodalOptions = _0[1];
    var _1 = (0, react_1.useState)(false), showSemanticRankerOption = _1[0], setShowSemanticRankerOption = _1[1];
    var _2 = (0, react_1.useState)(false), showQueryRewritingOption = _2[0], setShowQueryRewritingOption = _2[1];
    var _3 = (0, react_1.useState)(false), showReasoningEffortOption = _3[0], setShowReasoningEffortOption = _3[1];
    var _4 = (0, react_1.useState)(false), showVectorOption = _4[0], setShowVectorOption = _4[1];
    var _5 = (0, react_1.useState)(false), showUserUpload = _5[0], setShowUserUpload = _5[1];
    var _6 = (0, react_1.useState)(false), showLanguagePicker = _6[0], setshowLanguagePicker = _6[1];
    var _7 = (0, react_1.useState)(false), showSpeechInput = _7[0], setShowSpeechInput = _7[1];
    var _8 = (0, react_1.useState)(false), showSpeechOutputBrowser = _8[0], setShowSpeechOutputBrowser = _8[1];
    var _9 = (0, react_1.useState)(false), showSpeechOutputAzure = _9[0], setShowSpeechOutputAzure = _9[1];
    var audio = (0, react_1.useRef)(new Audio()).current;
    var _10 = (0, react_1.useState)(false), isPlaying = _10[0], setIsPlaying = _10[1];
    var _11 = (0, react_1.useState)(false), showAgenticRetrievalOption = _11[0], setShowAgenticRetrievalOption = _11[1];
    var _12 = (0, react_1.useState)(false), useAgenticRetrieval = _12[0], setUseAgenticRetrieval = _12[1];
    var lastQuestionRef = (0, react_1.useRef)("");
    var _13 = (0, react_1.useState)(false), isLoading = _13[0], setIsLoading = _13[1];
    var _14 = (0, react_1.useState)(), error = _14[0], setError = _14[1];
    var _15 = (0, react_1.useState)(), answer = _15[0], setAnswer = _15[1];
    // For the Ask tab, this array will hold a maximum of one URL
    var _16 = (0, react_1.useState)([]), speechUrls = _16[0], setSpeechUrls = _16[1];
    var speechConfig = {
        speechUrls: speechUrls,
        setSpeechUrls: setSpeechUrls,
        audio: audio,
        isPlaying: isPlaying,
        setIsPlaying: setIsPlaying
    };
    var _17 = (0, react_1.useState)(), activeCitation = _17[0], setActiveCitation = _17[1];
    var _18 = (0, react_1.useState)(undefined), activeAnalysisPanelTab = _18[0], setActiveAnalysisPanelTab = _18[1];
    var client = authConfig_1.useLogin ? (0, msal_react_1.useMsal)().instance : undefined;
    var loggedIn = (0, react_1.useContext)(loginContext_1.LoginContext).loggedIn;
    var getConfig = function () { return __awaiter(_this, void 0, void 0, function () {
        return __generator(this, function (_a) {
            (0, api_1.configApi)().then(function (config) {
                setShowMultimodalOptions(config.showMultimodalOptions);
                if (config.showMultimodalOptions) {
                    // Initialize from server config so defaults follow deployment settings
                    setSendTextSources(config.ragSendTextSources !== undefined ? config.ragSendTextSources : true);
                    setSendImageSources(config.ragSendImageSources);
                    setSearchTextEmbeddings(config.ragSearchTextEmbeddings);
                    setSearchImageEmbeddings(config.ragSearchImageEmbeddings);
                }
                setUseSemanticRanker(config.showSemanticRankerOption);
                setShowSemanticRankerOption(config.showSemanticRankerOption);
                setUseQueryRewriting(config.showQueryRewritingOption);
                setShowQueryRewritingOption(config.showQueryRewritingOption);
                setShowReasoningEffortOption(config.showReasoningEffortOption);
                if (config.showReasoningEffortOption) {
                    setReasoningEffort(config.defaultReasoningEffort);
                }
                setShowVectorOption(config.showVectorOption);
                if (!config.showVectorOption) {
                    setRetrievalMode(api_1.RetrievalMode.Text);
                }
                setShowUserUpload(config.showUserUpload);
                setshowLanguagePicker(config.showLanguagePicker);
                setShowSpeechInput(config.showSpeechInput);
                setShowSpeechOutputBrowser(config.showSpeechOutputBrowser);
                setShowSpeechOutputAzure(config.showSpeechOutputAzure);
                setShowAgenticRetrievalOption(config.showAgenticRetrievalOption);
                setUseAgenticRetrieval(config.showAgenticRetrievalOption);
                if (config.showAgenticRetrievalOption) {
                    setRetrieveCount(10);
                }
            });
            return [2 /*return*/];
        });
    }); };
    (0, react_1.useEffect)(function () {
        getConfig();
    }, []);
    var makeApiRequest = function (question) { return __awaiter(_this, void 0, void 0, function () {
        var token, _a, request, result, e_1;
        return __generator(this, function (_b) {
            switch (_b.label) {
                case 0:
                    lastQuestionRef.current = question;
                    error && setError(undefined);
                    setIsLoading(true);
                    setActiveCitation(undefined);
                    setActiveAnalysisPanelTab(undefined);
                    if (!client) return [3 /*break*/, 2];
                    return [4 /*yield*/, (0, authConfig_1.getToken)(client)];
                case 1:
                    _a = _b.sent();
                    return [3 /*break*/, 3];
                case 2:
                    _a = undefined;
                    _b.label = 3;
                case 3:
                    token = _a;
                    _b.label = 4;
                case 4:
                    _b.trys.push([4, 6, 7, 8]);
                    request = {
                        messages: [
                            {
                                content: question,
                                role: "user"
                            }
                        ],
                        context: {
                            overrides: __assign({ prompt_template: promptTemplate.length === 0 ? undefined : promptTemplate, prompt_template_prefix: promptTemplatePrefix.length === 0 ? undefined : promptTemplatePrefix, prompt_template_suffix: promptTemplateSuffix.length === 0 ? undefined : promptTemplateSuffix, include_category: includeCategory.length === 0 ? undefined : includeCategory, exclude_category: excludeCategory.length === 0 ? undefined : excludeCategory, top: retrieveCount, results_merge_strategy: resultsMergeStrategy, temperature: temperature, minimum_reranker_score: minimumRerankerScore, minimum_search_score: minimumSearchScore, retrieval_mode: retrievalMode, semantic_ranker: useSemanticRanker, semantic_captions: useSemanticCaptions, query_rewriting: useQueryRewriting, reasoning_effort: reasoningEffort, use_oid_security_filter: useOidSecurityFilter, use_groups_security_filter: useGroupsSecurityFilter, search_text_embeddings: searchTextEmbeddings, search_image_embeddings: searchImageEmbeddings, send_text_sources: sendTextSources, send_image_sources: sendImageSources, language: i18n.language, use_agentic_retrieval: useAgenticRetrieval }, (seed !== null ? { seed: seed } : {}))
                        },
                        // AI Chat Protocol: Client must pass on any session state received from the server
                        session_state: answer ? answer.session_state : null
                    };
                    return [4 /*yield*/, (0, api_1.askApi)(request, token)];
                case 5:
                    result = _b.sent();
                    setAnswer(result);
                    setSpeechUrls([null]);
                    return [3 /*break*/, 8];
                case 6:
                    e_1 = _b.sent();
                    setError(e_1);
                    return [3 /*break*/, 8];
                case 7:
                    setIsLoading(false);
                    return [7 /*endfinally*/];
                case 8: return [2 /*return*/];
            }
        });
    }); };
    var handleSettingsChange = function (field, value) {
        switch (field) {
            case "promptTemplate":
                setPromptTemplate(value);
                break;
            case "promptTemplatePrefix":
                setPromptTemplatePrefix(value);
                break;
            case "promptTemplateSuffix":
                setPromptTemplateSuffix(value);
                break;
            case "temperature":
                setTemperature(value);
                break;
            case "seed":
                setSeed(value);
                break;
            case "minimumRerankerScore":
                setMinimumRerankerScore(value);
                break;
            case "minimumSearchScore":
                setMinimumSearchScore(value);
                break;
            case "retrieveCount":
                setRetrieveCount(value);
                break;
            case "resultsMergeStrategy":
                setResultsMergeStrategy(value);
                break;
            case "useSemanticRanker":
                setUseSemanticRanker(value);
                break;
            case "useSemanticCaptions":
                setUseSemanticCaptions(value);
                break;
            case "useQueryRewriting":
                setUseQueryRewriting(value);
                break;
            case "reasoningEffort":
                setReasoningEffort(value);
                break;
            case "excludeCategory":
                setExcludeCategory(value);
                break;
            case "includeCategory":
                setIncludeCategory(value);
                break;
            case "useOidSecurityFilter":
                setUseOidSecurityFilter(value);
                break;
            case "useGroupsSecurityFilter":
                setUseGroupsSecurityFilter(value);
                break;
            case "llmInputs":
                break;
            case "sendTextSources":
                setSendTextSources(value);
                break;
            case "sendImageSources":
                setSendImageSources(value);
                break;
            case "searchTextEmbeddings":
                setSearchTextEmbeddings(value);
                break;
            case "searchImageEmbeddings":
                setSearchImageEmbeddings(value);
                break;
            case "retrievalMode":
                setRetrievalMode(value);
                break;
            case "useAgenticRetrieval":
                setUseAgenticRetrieval(value);
        }
    };
    var onExampleClicked = function (example) {
        makeApiRequest(example);
        setQuestion(example);
    };
    var onShowCitation = function (citation) {
        if (activeCitation === citation && activeAnalysisPanelTab === AnalysisPanel_1.AnalysisPanelTabs.CitationTab) {
            setActiveAnalysisPanelTab(undefined);
        }
        else {
            setActiveCitation(citation);
            setActiveAnalysisPanelTab(AnalysisPanel_1.AnalysisPanelTabs.CitationTab);
        }
    };
    var onToggleTab = function (tab) {
        if (activeAnalysisPanelTab === tab) {
            setActiveAnalysisPanelTab(undefined);
        }
        else {
            setActiveAnalysisPanelTab(tab);
        }
    };
    var onUseOidSecurityFilterChange = function (_ev, checked) {
        setUseOidSecurityFilter(!!checked);
    };
    var onUseGroupsSecurityFilterChange = function (_ev, checked) {
        setUseGroupsSecurityFilter(!!checked);
    };
    var _19 = (0, react_i18next_1.useTranslation)(), t = _19.t, i18n = _19.i18n;
    return (<div className={Ask_module_css_1.default.askContainer}>
            {/* Setting the page title using react-helmet-async */}
            <react_helmet_async_1.Helmet>
                <title>{t("pageTitle")}</title>
            </react_helmet_async_1.Helmet>
            <div className={Ask_module_css_1.default.askTopSection}>
                <div className={Ask_module_css_1.default.commandsContainer}>
                    {showUserUpload && <UploadFile_1.UploadFile className={Ask_module_css_1.default.commandButton} disabled={!loggedIn}/>}
                    <SettingsButton_1.SettingsButton className={Ask_module_css_1.default.commandButton} onClick={function () { return setIsConfigPanelOpen(!isConfigPanelOpen); }}/>
                </div>
                <h1 className={Ask_module_css_1.default.askTitle}>{t("askTitle")}</h1>
                <div className={Ask_module_css_1.default.askQuestionInput}>
                    <QuestionInput_1.QuestionInput placeholder={t("multimodalExamples.placeholder")} disabled={isLoading} initQuestion={question} onSend={function (question) { return makeApiRequest(question); }} showSpeechInput={showSpeechInput}/>
                </div>
            </div>
            <div className={Ask_module_css_1.default.askBottomSection}>
                {isLoading && <react_2.Spinner label={t("generatingAnswer")}/>}
                {!lastQuestionRef.current && (<div className={Ask_module_css_1.default.askTopSection}>
                        {showLanguagePicker && <LanguagePicker_1.LanguagePicker onLanguageChange={function (newLang) { return i18n.changeLanguage(newLang); }}/>}
                        <Example_1.ExampleList onExampleClicked={onExampleClicked} useMultimodalAnswering={showMultimodalOptions}/>
                    </div>)}
                {!isLoading && answer && !error && (<div className={Ask_module_css_1.default.askAnswerContainer}>
                        <Answer_1.Answer answer={answer} index={0} speechConfig={speechConfig} isStreaming={false} onCitationClicked={function (x) { return onShowCitation(x); }} onThoughtProcessClicked={function () { return onToggleTab(AnalysisPanel_1.AnalysisPanelTabs.ThoughtProcessTab); }} onSupportingContentClicked={function () { return onToggleTab(AnalysisPanel_1.AnalysisPanelTabs.SupportingContentTab); }} showSpeechOutputAzure={showSpeechOutputAzure} showSpeechOutputBrowser={showSpeechOutputBrowser}/>
                    </div>)}
                {error ? (<div className={Ask_module_css_1.default.askAnswerContainer}>
                        <Answer_1.AnswerError error={error.toString()} onRetry={function () { return makeApiRequest(lastQuestionRef.current); }}/>
                    </div>) : null}
                {activeAnalysisPanelTab && answer && (<AnalysisPanel_1.AnalysisPanel className={Ask_module_css_1.default.askAnalysisPanel} activeCitation={activeCitation} onActiveTabChanged={function (x) { return onToggleTab(x); }} citationHeight="600px" answer={answer} activeTab={activeAnalysisPanelTab}/>)}
            </div>

            <react_2.Panel headerText={t("labels.headerText")} isOpen={isConfigPanelOpen} isBlocking={false} onDismiss={function () { return setIsConfigPanelOpen(false); }} closeButtonAriaLabel={t("labels.closeButton")} onRenderFooterContent={function () { return <react_2.DefaultButton onClick={function () { return setIsConfigPanelOpen(false); }}>{t("labels.closeButton")}</react_2.DefaultButton>; }} isFooterAtBottom={true}>
                <Settings_1.Settings promptTemplate={promptTemplate} promptTemplatePrefix={promptTemplatePrefix} promptTemplateSuffix={promptTemplateSuffix} temperature={temperature} retrieveCount={retrieveCount} resultsMergeStrategy={resultsMergeStrategy} seed={seed} minimumSearchScore={minimumSearchScore} minimumRerankerScore={minimumRerankerScore} useSemanticRanker={useSemanticRanker} useSemanticCaptions={useSemanticCaptions} useQueryRewriting={useQueryRewriting} reasoningEffort={reasoningEffort} excludeCategory={excludeCategory} includeCategory={includeCategory} retrievalMode={retrievalMode} sendTextSources={sendTextSources} sendImageSources={sendImageSources} searchTextEmbeddings={searchTextEmbeddings} searchImageEmbeddings={searchImageEmbeddings} showSemanticRankerOption={showSemanticRankerOption} showQueryRewritingOption={showQueryRewritingOption} showReasoningEffortOption={showReasoningEffortOption} showMultimodalOptions={showMultimodalOptions} showVectorOption={showVectorOption} useOidSecurityFilter={useOidSecurityFilter} useGroupsSecurityFilter={useGroupsSecurityFilter} useLogin={!!authConfig_1.useLogin} loggedIn={loggedIn} requireAccessControl={authConfig_1.requireAccessControl} showAgenticRetrievalOption={showAgenticRetrievalOption} useAgenticRetrieval={useAgenticRetrieval} onChange={handleSettingsChange}/>
                {authConfig_1.useLogin && <TokenClaimsDisplay_1.TokenClaimsDisplay />}
            </react_2.Panel>
        </div>);
}
Component.displayName = "Ask";
