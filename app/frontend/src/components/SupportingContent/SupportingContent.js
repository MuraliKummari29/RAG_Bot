"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.SupportingContent = void 0;
var SupportingContentParser_1 = require("./SupportingContentParser");
var SupportingContent_module_css_1 = require("./SupportingContent.module.css");
var SupportingContent = function (_a) {
    var supportingContent = _a.supportingContent;
    var textItems = Array.isArray(supportingContent) ? supportingContent : supportingContent.text;
    var imageItems = !Array.isArray(supportingContent) ? supportingContent === null || supportingContent === void 0 ? void 0 : supportingContent.images : [];
    return (<ul className={SupportingContent_module_css_1.default.supportingContentNavList}>
            {textItems.map(function (c, ind) {
            var parsed = (0, SupportingContentParser_1.parseSupportingContentItem)(c);
            return (<li className={SupportingContent_module_css_1.default.supportingContentItem} key={"supporting-content-text-".concat(ind)}>
                        <h4 className={SupportingContent_module_css_1.default.supportingContentItemHeader}>{parsed.title}</h4>
                        <p className={SupportingContent_module_css_1.default.supportingContentItemText} dangerouslySetInnerHTML={{ __html: parsed.content }}/>
                    </li>);
        })}
            {imageItems === null || imageItems === void 0 ? void 0 : imageItems.map(function (img, ind) {
            return (<li className={SupportingContent_module_css_1.default.supportingContentItem} key={"supporting-content-image-".concat(ind)}>
                        <img className={SupportingContent_module_css_1.default.supportingContentItemImage} src={img}/>
                    </li>);
        })}
        </ul>);
};
exports.SupportingContent = SupportingContent;
