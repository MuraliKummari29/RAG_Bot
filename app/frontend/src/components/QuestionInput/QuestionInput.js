"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.QuestionInput = void 0;
var react_1 = require("react");
var react_2 = require("@fluentui/react");
var react_components_1 = require("@fluentui/react-components");
var react_icons_1 = require("@fluentui/react-icons");
var react_i18next_1 = require("react-i18next");
var QuestionInput_module_css_1 = require("./QuestionInput.module.css");
var SpeechInput_1 = require("./SpeechInput");
var loginContext_1 = require("../../loginContext");
var authConfig_1 = require("../../authConfig");
var QuestionInput = function (_a) {
    var onSend = _a.onSend, disabled = _a.disabled, placeholder = _a.placeholder, clearOnSend = _a.clearOnSend, initQuestion = _a.initQuestion, showSpeechInput = _a.showSpeechInput;
    var _b = (0, react_1.useState)(""), question = _b[0], setQuestion = _b[1];
    var loggedIn = (0, react_1.useContext)(loginContext_1.LoginContext).loggedIn;
    var t = (0, react_i18next_1.useTranslation)().t;
    var _c = (0, react_1.useState)(false), isComposing = _c[0], setIsComposing = _c[1];
    (0, react_1.useEffect)(function () {
        initQuestion && setQuestion(initQuestion);
    }, [initQuestion]);
    var sendQuestion = function () {
        if (disabled || !question.trim()) {
            return;
        }
        onSend(question);
        if (clearOnSend) {
            setQuestion("");
        }
    };
    var onEnterPress = function (ev) {
        if (isComposing)
            return;
        if (ev.key === "Enter" && !ev.shiftKey) {
            ev.preventDefault();
            sendQuestion();
        }
    };
    var handleCompositionStart = function () {
        setIsComposing(true);
    };
    var handleCompositionEnd = function () {
        setIsComposing(false);
    };
    var onQuestionChange = function (_ev, newValue) {
        if (!newValue) {
            setQuestion("");
        }
        else if (newValue.length <= 1000) {
            setQuestion(newValue);
        }
    };
    var disableRequiredAccessControl = authConfig_1.requireLogin && !loggedIn;
    var sendQuestionDisabled = disabled || !question.trim() || disableRequiredAccessControl;
    if (disableRequiredAccessControl) {
        placeholder = "Please login to continue...";
    }
    return (<react_2.Stack horizontal className={QuestionInput_module_css_1.default.questionInputContainer}>
            <react_2.TextField className={QuestionInput_module_css_1.default.questionInputTextArea} disabled={disableRequiredAccessControl} placeholder={placeholder} multiline resizable={false} borderless value={question} onChange={onQuestionChange} onKeyDown={onEnterPress} onCompositionStart={handleCompositionStart} onCompositionEnd={handleCompositionEnd}/>
            <div className={QuestionInput_module_css_1.default.questionInputButtonsContainer}>
                <react_components_1.Tooltip content={t("tooltips.submitQuestion")} relationship="label">
                    <react_components_1.Button size="large" icon={<react_icons_1.Send28Filled primaryFill="rgba(115, 118, 225, 1)"/>} disabled={sendQuestionDisabled} onClick={sendQuestion}/>
                </react_components_1.Tooltip>
            </div>
            {showSpeechInput && <SpeechInput_1.SpeechInput updateQuestion={setQuestion}/>}
        </react_2.Stack>);
};
exports.QuestionInput = QuestionInput;
