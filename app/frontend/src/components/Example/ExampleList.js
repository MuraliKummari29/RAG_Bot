"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.ExampleList = void 0;
var Example_1 = require("./Example");
var react_i18next_1 = require("react-i18next");
var Example_module_css_1 = require("./Example.module.css");
var ExampleList = function (_a) {
    var onExampleClicked = _a.onExampleClicked, useMultimodalAnswering = _a.useMultimodalAnswering;
    var t = (0, react_i18next_1.useTranslation)().t;
    var DEFAULT_EXAMPLES = [t("defaultExamples.1"), t("defaultExamples.2"), t("defaultExamples.3")];
    var MULTIMODAL_EXAMPLES = [t("multimodalExamples.1"), t("multimodalExamples.2"), t("multimodalExamples.3")];
    return (<ul className={Example_module_css_1.default.examplesNavList}>
            {(useMultimodalAnswering ? MULTIMODAL_EXAMPLES : DEFAULT_EXAMPLES).map(function (question, i) { return (<li key={i}>
                    <Example_1.Example text={question} value={question} onClick={onExampleClicked}/>
                </li>); })}
        </ul>);
};
exports.ExampleList = ExampleList;
