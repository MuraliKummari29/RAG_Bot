"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Answer = void 0;
var react_1 = require("react");
var react_2 = require("@fluentui/react");
var react_i18next_1 = require("react-i18next");
var dompurify_1 = require("dompurify");
var react_markdown_1 = require("react-markdown");
var remark_gfm_1 = require("remark-gfm");
var rehype_raw_1 = require("rehype-raw");
var Answer_module_css_1 = require("./Answer.module.css");
var api_1 = require("../../api");
var AnswerParser_1 = require("./AnswerParser");
var AnswerIcon_1 = require("./AnswerIcon");
var SpeechOutputBrowser_1 = require("./SpeechOutputBrowser");
var SpeechOutputAzure_1 = require("./SpeechOutputAzure");
var Answer = function (_a) {
    var _b, _c;
    var answer = _a.answer, index = _a.index, speechConfig = _a.speechConfig, isSelected = _a.isSelected, isStreaming = _a.isStreaming, onCitationClicked = _a.onCitationClicked, onThoughtProcessClicked = _a.onThoughtProcessClicked, onSupportingContentClicked = _a.onSupportingContentClicked, onFollowupQuestionClicked = _a.onFollowupQuestionClicked, showFollowupQuestions = _a.showFollowupQuestions, showSpeechOutputAzure = _a.showSpeechOutputAzure, showSpeechOutputBrowser = _a.showSpeechOutputBrowser;
    var followupQuestions = (_b = answer.context) === null || _b === void 0 ? void 0 : _b.followup_questions;
    var parsedAnswer = (0, react_1.useMemo)(function () { return (0, AnswerParser_1.parseAnswerToHtml)(answer, isStreaming, onCitationClicked); }, [answer]);
    var t = (0, react_i18next_1.useTranslation)().t;
    var sanitizedAnswerHtml = dompurify_1.default.sanitize(parsedAnswer.answerHtml);
    var _d = (0, react_1.useState)(false), copied = _d[0], setCopied = _d[1];
    var handleCopy = function () {
        // Single replace to remove all HTML tags to remove the citations
        var textToCopy = sanitizedAnswerHtml.replace(/<a [^>]*><sup>\d+<\/sup><\/a>|<[^>]+>/g, "");
        navigator.clipboard
            .writeText(textToCopy)
            .then(function () {
            setCopied(true);
            setTimeout(function () { return setCopied(false); }, 2000);
        })
            .catch(function (err) { return console.error("Failed to copy text: ", err); });
    };
    return (<react_2.Stack className={"".concat(Answer_module_css_1.default.answerContainer, " ").concat(isSelected && Answer_module_css_1.default.selected)} verticalAlign="space-between">
            <react_2.Stack.Item>
                <react_2.Stack horizontal horizontalAlign="space-between">
                    <AnswerIcon_1.AnswerIcon />
                    <div>
                        <react_2.IconButton style={{ color: "black" }} iconProps={{ iconName: copied ? "CheckMark" : "Copy" }} title={copied ? t("tooltips.copied") : t("tooltips.copy")} ariaLabel={copied ? t("tooltips.copied") : t("tooltips.copy")} onClick={handleCopy}/>
                        <react_2.IconButton style={{ color: "black" }} iconProps={{ iconName: "Lightbulb" }} title={t("tooltips.showThoughtProcess")} ariaLabel={t("tooltips.showThoughtProcess")} onClick={function () { return onThoughtProcessClicked(); }} disabled={!((_c = answer.context.thoughts) === null || _c === void 0 ? void 0 : _c.length) || isStreaming}/>
                        <react_2.IconButton style={{ color: "black" }} iconProps={{ iconName: "ClipboardList" }} title={t("tooltips.showSupportingContent")} ariaLabel={t("tooltips.showSupportingContent")} onClick={function () { return onSupportingContentClicked(); }} disabled={!answer.context.data_points || isStreaming}/>
                        {showSpeechOutputAzure && (<SpeechOutputAzure_1.SpeechOutputAzure answer={sanitizedAnswerHtml} index={index} speechConfig={speechConfig} isStreaming={isStreaming}/>)}
                        {showSpeechOutputBrowser && <SpeechOutputBrowser_1.SpeechOutputBrowser answer={sanitizedAnswerHtml}/>}
                    </div>
                </react_2.Stack>
            </react_2.Stack.Item>

            <react_2.Stack.Item grow>
                <div className={Answer_module_css_1.default.answerText}>
                    <react_markdown_1.default children={sanitizedAnswerHtml} rehypePlugins={[rehype_raw_1.default]} remarkPlugins={[remark_gfm_1.default]}/>
                </div>
            </react_2.Stack.Item>

            {!!parsedAnswer.citations.length && (<react_2.Stack.Item>
                    <react_2.Stack horizontal wrap tokens={{ childrenGap: 5 }}>
                        <span className={Answer_module_css_1.default.citationLearnMore}>{t("citationWithColon")}</span>
                        {parsedAnswer.citations.map(function (x, i) {
                var path = (0, api_1.getCitationFilePath)(x);
                // Strip out the image filename in parentheses if it exists
                var strippedPath = path.replace(/\([^)]*\)$/, "");
                return (<a key={i} className={Answer_module_css_1.default.citation} title={x} onClick={function () { return onCitationClicked(strippedPath); }}>
                                    {"".concat(++i, ". ").concat(x)}
                                </a>);
            })}
                    </react_2.Stack>
                </react_2.Stack.Item>)}

            {!!(followupQuestions === null || followupQuestions === void 0 ? void 0 : followupQuestions.length) && showFollowupQuestions && onFollowupQuestionClicked && (<react_2.Stack.Item>
                    <react_2.Stack horizontal wrap className={"".concat(!!parsedAnswer.citations.length ? Answer_module_css_1.default.followupQuestionsList : "")} tokens={{ childrenGap: 6 }}>
                        <span className={Answer_module_css_1.default.followupQuestionLearnMore}>{t("followupQuestions")}</span>
                        {followupQuestions.map(function (x, i) {
                return (<a key={i} className={Answer_module_css_1.default.followupQuestion} title={x} onClick={function () { return onFollowupQuestionClicked(x); }}>
                                    {"".concat(x)}
                                </a>);
            })}
                    </react_2.Stack>
                </react_2.Stack.Item>)}
        </react_2.Stack>);
};
exports.Answer = Answer;
