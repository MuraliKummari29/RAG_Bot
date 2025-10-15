"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.SettingsButton = void 0;
var react_icons_1 = require("@fluentui/react-icons");
var react_components_1 = require("@fluentui/react-components");
var react_i18next_1 = require("react-i18next");
var SettingsButton_module_css_1 = require("./SettingsButton.module.css");
var SettingsButton = function (_a) {
    var className = _a.className, onClick = _a.onClick;
    var t = (0, react_i18next_1.useTranslation)().t;
    return (<div className={"".concat(SettingsButton_module_css_1.default.container, " ").concat(className !== null && className !== void 0 ? className : "")}>
            <react_components_1.Button icon={<react_icons_1.Settings24Regular />} onClick={onClick}>
                {t("developerSettings")}
            </react_components_1.Button>
        </div>);
};
exports.SettingsButton = SettingsButton;
