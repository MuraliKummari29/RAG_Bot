"use strict";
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
exports.AnalysisPanel = void 0;
var react_1 = require("@fluentui/react");
var react_i18next_1 = require("react-i18next");
var AnalysisPanel_module_css_1 = require("./AnalysisPanel.module.css");
var SupportingContent_1 = require("../SupportingContent");
var AnalysisPanelTabs_1 = require("./AnalysisPanelTabs");
var ThoughtProcess_1 = require("./ThoughtProcess");
var MarkdownViewer_1 = require("../MarkdownViewer");
var msal_react_1 = require("@azure/msal-react");
var api_1 = require("../../api");
var authConfig_1 = require("../../authConfig");
var react_2 = require("react");
var pivotItemDisabledStyle = { disabled: true, style: { color: "grey" } };
var AnalysisPanel = function (_a) {
    var answer = _a.answer, activeTab = _a.activeTab, activeCitation = _a.activeCitation, citationHeight = _a.citationHeight, className = _a.className, onActiveTabChanged = _a.onActiveTabChanged;
    var isDisabledThoughtProcessTab = !answer.context.thoughts;
    var isDisabledSupportingContentTab = !answer.context.data_points;
    var isDisabledCitationTab = !activeCitation;
    var _b = (0, react_2.useState)(""), citation = _b[0], setCitation = _b[1];
    var client = authConfig_1.useLogin ? (0, msal_react_1.useMsal)().instance : undefined;
    var t = (0, react_i18next_1.useTranslation)().t;
    var fetchCitation = function () { return __awaiter(void 0, void 0, void 0, function () {
        var token, _a, originalHash, response, _b, _c, citationContent, citationObjectUrl;
        var _d;
        return __generator(this, function (_e) {
            switch (_e.label) {
                case 0:
                    if (!client) return [3 /*break*/, 2];
                    return [4 /*yield*/, (0, authConfig_1.getToken)(client)];
                case 1:
                    _a = _e.sent();
                    return [3 /*break*/, 3];
                case 2:
                    _a = undefined;
                    _e.label = 3;
                case 3:
                    token = _a;
                    if (!activeCitation) return [3 /*break*/, 7];
                    originalHash = activeCitation.indexOf("#") ? activeCitation.split("#")[1] : "";
                    _b = fetch;
                    _c = [activeCitation];
                    _d = {
                        method: "GET"
                    };
                    return [4 /*yield*/, (0, api_1.getHeaders)(token)];
                case 4: return [4 /*yield*/, _b.apply(void 0, _c.concat([(_d.headers = _e.sent(),
                            _d)]))];
                case 5:
                    response = _e.sent();
                    return [4 /*yield*/, response.blob()];
                case 6:
                    citationContent = _e.sent();
                    citationObjectUrl = URL.createObjectURL(citationContent);
                    // Add hash back to the new blob URL
                    if (originalHash) {
                        citationObjectUrl += "#" + originalHash;
                    }
                    setCitation(citationObjectUrl);
                    _e.label = 7;
                case 7: return [2 /*return*/];
            }
        });
    }); };
    (0, react_2.useEffect)(function () {
        fetchCitation();
    }, []);
    var renderFileViewer = function () {
        var _a;
        if (!activeCitation) {
            return null;
        }
        var fileExtension = (_a = activeCitation.split(".").pop()) === null || _a === void 0 ? void 0 : _a.toLowerCase();
        switch (fileExtension) {
            case "png":
                return <img src={citation} className={AnalysisPanel_module_css_1.default.citationImg} alt="Citation Image"/>;
            case "md":
                return <MarkdownViewer_1.MarkdownViewer src={activeCitation}/>;
            default:
                return <iframe title="Citation" src={citation} width="100%" height={citationHeight}/>;
        }
    };
    return (<react_1.Pivot className={className} selectedKey={activeTab} onLinkClick={function (pivotItem) { return pivotItem && onActiveTabChanged(pivotItem.props.itemKey); }}>
            <react_1.PivotItem itemKey={AnalysisPanelTabs_1.AnalysisPanelTabs.ThoughtProcessTab} headerText={t("headerTexts.thoughtProcess")} headerButtonProps={isDisabledThoughtProcessTab ? pivotItemDisabledStyle : undefined}>
                <ThoughtProcess_1.ThoughtProcess thoughts={answer.context.thoughts || []}/>
            </react_1.PivotItem>
            <react_1.PivotItem itemKey={AnalysisPanelTabs_1.AnalysisPanelTabs.SupportingContentTab} headerText={t("headerTexts.supportingContent")} headerButtonProps={isDisabledSupportingContentTab ? pivotItemDisabledStyle : undefined}>
                <SupportingContent_1.SupportingContent supportingContent={answer.context.data_points}/>
            </react_1.PivotItem>
            <react_1.PivotItem itemKey={AnalysisPanelTabs_1.AnalysisPanelTabs.CitationTab} headerText={t("headerTexts.citation")} headerButtonProps={isDisabledCitationTab ? pivotItemDisabledStyle : undefined}>
                {renderFileViewer()}
            </react_1.PivotItem>
        </react_1.Pivot>);
};
exports.AnalysisPanel = AnalysisPanel;
