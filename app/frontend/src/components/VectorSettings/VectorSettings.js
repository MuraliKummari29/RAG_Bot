"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.VectorSettings = void 0;
var react_1 = require("react");
var react_2 = require("@fluentui/react");
var react_hooks_1 = require("@fluentui/react-hooks");
var react_i18next_1 = require("react-i18next");
var VectorSettings_module_css_1 = require("./VectorSettings.module.css");
var HelpCallout_1 = require("../../components/HelpCallout");
var api_1 = require("../../api");
var VectorSettings = function (_a) {
    var updateRetrievalMode = _a.updateRetrievalMode, updateSearchTextEmbeddings = _a.updateSearchTextEmbeddings, updateSearchImageEmbeddings = _a.updateSearchImageEmbeddings, showImageOptions = _a.showImageOptions, defaultRetrievalMode = _a.defaultRetrievalMode, _b = _a.defaultSearchTextEmbeddings, defaultSearchTextEmbeddings = _b === void 0 ? true : _b, _c = _a.defaultSearchImageEmbeddings, defaultSearchImageEmbeddings = _c === void 0 ? true : _c;
    var _d = (0, react_1.useState)(defaultRetrievalMode || api_1.RetrievalMode.Hybrid), retrievalMode = _d[0], setRetrievalMode = _d[1];
    var _e = (0, react_1.useState)(defaultSearchTextEmbeddings), searchTextEmbeddings = _e[0], setSearchTextEmbeddings = _e[1];
    var _f = (0, react_1.useState)(defaultSearchImageEmbeddings), searchImageEmbeddings = _f[0], setSearchImageEmbeddings = _f[1];
    var onRetrievalModeChange = function (_ev, option) {
        setRetrievalMode((option === null || option === void 0 ? void 0 : option.data) || api_1.RetrievalMode.Hybrid);
        updateRetrievalMode((option === null || option === void 0 ? void 0 : option.data) || api_1.RetrievalMode.Hybrid);
    };
    var onSearchTextEmbeddingsChange = function (_ev, checked) {
        setSearchTextEmbeddings(checked || false);
        updateSearchTextEmbeddings(checked || false);
    };
    var onSearchImageEmbeddingsChange = function (_ev, checked) {
        setSearchImageEmbeddings(checked || false);
        updateSearchImageEmbeddings(checked || false);
    };
    // Only run if showImageOptions changes from true to false or false to true
    (0, react_1.useEffect)(function () {
        if (!showImageOptions) {
            // If images are disabled, we must disable image embeddings
            setSearchImageEmbeddings(false);
            updateSearchImageEmbeddings(false);
        }
        else {
            // When image options become available, reset to default
            setSearchImageEmbeddings(defaultSearchImageEmbeddings);
            updateSearchImageEmbeddings(defaultSearchImageEmbeddings);
        }
    }, [showImageOptions, updateSearchImageEmbeddings, defaultSearchImageEmbeddings]);
    var retrievalModeId = (0, react_hooks_1.useId)("retrievalMode");
    var retrievalModeFieldId = (0, react_hooks_1.useId)("retrievalModeField");
    var vectorFieldsId = (0, react_hooks_1.useId)("vectorFields");
    var vectorFieldsFieldId = (0, react_hooks_1.useId)("vectorFieldsField");
    var t = (0, react_i18next_1.useTranslation)().t;
    return (<react_2.Stack className={VectorSettings_module_css_1.default.container} tokens={{ childrenGap: 10 }}>
            <react_2.Dropdown id={retrievalModeFieldId} label={t("labels.retrievalMode.label")} selectedKey={retrievalMode.toString()} options={[
            {
                key: "hybrid",
                text: t("labels.retrievalMode.options.hybrid"),
                selected: retrievalMode == api_1.RetrievalMode.Hybrid,
                data: api_1.RetrievalMode.Hybrid
            },
            {
                key: "vectors",
                text: t("labels.retrievalMode.options.vectors"),
                selected: retrievalMode == api_1.RetrievalMode.Vectors,
                data: api_1.RetrievalMode.Vectors
            },
            { key: "text", text: t("labels.retrievalMode.options.texts"), selected: retrievalMode == api_1.RetrievalMode.Text, data: api_1.RetrievalMode.Text }
        ]} required onChange={onRetrievalModeChange} aria-labelledby={retrievalModeId} onRenderLabel={function (props) { return (<HelpCallout_1.HelpCallout labelId={retrievalModeId} fieldId={retrievalModeFieldId} helpText={t("helpTexts.retrievalMode")} label={props === null || props === void 0 ? void 0 : props.label}/>); }}/>

            {showImageOptions && [api_1.RetrievalMode.Vectors, api_1.RetrievalMode.Hybrid].includes(retrievalMode) && (<fieldset className={VectorSettings_module_css_1.default.fieldset}>
                    <legend className={VectorSettings_module_css_1.default.legend}>{t("labels.vector.label")}</legend>
                    <react_2.Stack tokens={{ childrenGap: 8 }}>
                        <react_2.Checkbox id={vectorFieldsFieldId + "-text"} label={t("labels.vector.options.embedding")} checked={searchTextEmbeddings} onChange={onSearchTextEmbeddingsChange} aria-labelledby={vectorFieldsId + "-text"} onRenderLabel={function (props) { return (<HelpCallout_1.HelpCallout labelId={vectorFieldsId + "-text"} fieldId={vectorFieldsFieldId + "-text"} helpText={t("helpTexts.textEmbeddings")} label={props === null || props === void 0 ? void 0 : props.label}/>); }}/>
                        <react_2.Checkbox id={vectorFieldsFieldId + "-image"} label={t("labels.vector.options.imageEmbedding")} checked={searchImageEmbeddings} onChange={onSearchImageEmbeddingsChange} aria-labelledby={vectorFieldsId + "-image"} onRenderLabel={function (props) { return (<HelpCallout_1.HelpCallout labelId={vectorFieldsId + "-image"} fieldId={vectorFieldsFieldId + "-image"} helpText={t("helpTexts.imageEmbeddings")} label={props === null || props === void 0 ? void 0 : props.label}/>); }}/>
                    </react_2.Stack>
                </fieldset>)}
        </react_2.Stack>);
};
exports.VectorSettings = VectorSettings;
