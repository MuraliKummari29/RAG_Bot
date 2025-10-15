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
exports.UploadFile = void 0;
var react_1 = require("react");
var react_2 = require("@fluentui/react");
var react_components_1 = require("@fluentui/react-components");
var react_icons_1 = require("@fluentui/react-icons");
var msal_react_1 = require("@azure/msal-react");
var react_i18next_1 = require("react-i18next");
var api_1 = require("../../api");
var authConfig_1 = require("../../authConfig");
var UploadFile_module_css_1 = require("./UploadFile.module.css");
var UploadFile = function (_a) {
    var className = _a.className, disabled = _a.disabled;
    // State variables to manage the component behavior
    var _b = (0, react_1.useState)(false), isCalloutVisible = _b[0], setIsCalloutVisible = _b[1];
    var _c = (0, react_1.useState)(false), isUploading = _c[0], setIsUploading = _c[1];
    var _d = (0, react_1.useState)(true), isLoading = _d[0], setIsLoading = _d[1];
    var _e = (0, react_1.useState)({}), deletionStatus = _e[0], setDeletionStatus = _e[1];
    var _f = (0, react_1.useState)(), uploadedFile = _f[0], setUploadedFile = _f[1];
    var _g = (0, react_1.useState)(), uploadedFileError = _g[0], setUploadedFileError = _g[1];
    var _h = (0, react_1.useState)([]), uploadedFiles = _h[0], setUploadedFiles = _h[1];
    var t = (0, react_i18next_1.useTranslation)().t;
    if (!authConfig_1.useLogin) {
        throw new Error("The UploadFile component requires useLogin to be true");
    }
    var client = (0, msal_react_1.useMsal)().instance;
    // Handler for the "Manage file uploads" button
    var handleButtonClick = function () { return __awaiter(void 0, void 0, void 0, function () {
        var idToken, error_1;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0:
                    setIsCalloutVisible(!isCalloutVisible); // Toggle the Callout visibility
                    _a.label = 1;
                case 1:
                    _a.trys.push([1, 3, , 4]);
                    return [4 /*yield*/, (0, authConfig_1.getToken)(client)];
                case 2:
                    idToken = _a.sent();
                    if (!idToken) {
                        throw new Error("No authentication token available");
                    }
                    listUploadedFiles(idToken);
                    return [3 /*break*/, 4];
                case 3:
                    error_1 = _a.sent();
                    console.error(error_1);
                    setIsLoading(false);
                    return [3 /*break*/, 4];
                case 4: return [2 /*return*/];
            }
        });
    }); };
    var listUploadedFiles = function (idToken) { return __awaiter(void 0, void 0, void 0, function () {
        return __generator(this, function (_a) {
            (0, api_1.listUploadedFilesApi)(idToken).then(function (files) {
                setIsLoading(false);
                setDeletionStatus({});
                setUploadedFiles(files);
            });
            return [2 /*return*/];
        });
    }); };
    var handleRemoveFile = function (filename) { return __awaiter(void 0, void 0, void 0, function () {
        var idToken, error_2;
        var _a, _b, _c;
        return __generator(this, function (_d) {
            switch (_d.label) {
                case 0:
                    setDeletionStatus(__assign(__assign({}, deletionStatus), (_a = {}, _a[filename] = "pending", _a)));
                    _d.label = 1;
                case 1:
                    _d.trys.push([1, 4, , 5]);
                    return [4 /*yield*/, (0, authConfig_1.getToken)(client)];
                case 2:
                    idToken = _d.sent();
                    if (!idToken) {
                        throw new Error("No authentication token available");
                    }
                    return [4 /*yield*/, (0, api_1.deleteUploadedFileApi)(filename, idToken)];
                case 3:
                    _d.sent();
                    setDeletionStatus(__assign(__assign({}, deletionStatus), (_b = {}, _b[filename] = "success", _b)));
                    listUploadedFiles(idToken);
                    return [3 /*break*/, 5];
                case 4:
                    error_2 = _d.sent();
                    setDeletionStatus(__assign(__assign({}, deletionStatus), (_c = {}, _c[filename] = "error", _c)));
                    console.error(error_2);
                    return [3 /*break*/, 5];
                case 5: return [2 /*return*/];
            }
        });
    }); };
    // Handler for the form submission (file upload)
    var handleUploadFile = function (e) { return __awaiter(void 0, void 0, void 0, function () {
        var file, formData, idToken, response, error_3;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0:
                    e.preventDefault();
                    if (!e.target.files || e.target.files.length === 0) {
                        return [2 /*return*/];
                    }
                    setIsUploading(true); // Start the loading state
                    file = e.target.files[0];
                    formData = new FormData();
                    formData.append("file", file);
                    _a.label = 1;
                case 1:
                    _a.trys.push([1, 4, , 5]);
                    return [4 /*yield*/, (0, authConfig_1.getToken)(client)];
                case 2:
                    idToken = _a.sent();
                    if (!idToken) {
                        throw new Error("No authentication token available");
                    }
                    return [4 /*yield*/, (0, api_1.uploadFileApi)(formData, idToken)];
                case 3:
                    response = _a.sent();
                    setUploadedFile(response);
                    setIsUploading(false);
                    setUploadedFileError(undefined);
                    listUploadedFiles(idToken);
                    return [3 /*break*/, 5];
                case 4:
                    error_3 = _a.sent();
                    console.error(error_3);
                    setIsUploading(false);
                    setUploadedFileError(t("upload.uploadedFileError"));
                    return [3 /*break*/, 5];
                case 5: return [2 /*return*/];
            }
        });
    }); };
    return (<div className={"".concat(UploadFile_module_css_1.default.container, " ").concat(className !== null && className !== void 0 ? className : "")}>
            <div>
                <react_components_1.Button id="calloutButton" icon={<react_icons_1.Add24Regular />} disabled={disabled} onClick={handleButtonClick}>
                    {t("upload.manageFileUploads")}
                </react_components_1.Button>

                {isCalloutVisible && (<react_2.Callout role="dialog" gapSpace={0} className={UploadFile_module_css_1.default.callout} target="#calloutButton" onDismiss={function () { return setIsCalloutVisible(false); }} setInitialFocus>
                        <form encType="multipart/form-data">
                            <div>
                                <react_2.Label>{t("upload.fileLabel")}</react_2.Label>
                                <input accept=".txt, .md, .json, .png, .jpg, .jpeg, .bmp, .heic, .tiff, .pdf, .docx, .xlsx, .pptx, .html" className={UploadFile_module_css_1.default.chooseFiles} type="file" onChange={handleUploadFile}/>
                            </div>
                        </form>

                        {/* Show a loading message while files are being uploaded */}
                        {isUploading && <react_2.Text>{t("upload.uploadingFiles")}</react_2.Text>}
                        {!isUploading && uploadedFileError && <react_2.Text>{uploadedFileError}</react_2.Text>}
                        {!isUploading && uploadedFile && <react_2.Text>{uploadedFile.message}</react_2.Text>}

                        {/* Display the list of already uploaded */}
                        <h3>{t("upload.uploadedFilesLabel")}</h3>

                        {isLoading && <react_2.Text>{t("upload.loading")}</react_2.Text>}
                        {!isLoading && uploadedFiles.length === 0 && <react_2.Text>{t("upload.noFilesUploaded")}</react_2.Text>}
                        {uploadedFiles.map(function (filename, index) {
                return (<div key={index} className={UploadFile_module_css_1.default.list}>
                                    <div className={UploadFile_module_css_1.default.item}>{filename}</div>
                                    {/* Button to remove a file from the list */}
                                    <react_components_1.Button icon={<react_icons_1.Delete24Regular />} onClick={function () { return handleRemoveFile(filename); }} disabled={deletionStatus[filename] === "pending" || deletionStatus[filename] === "success"}>
                                        {!deletionStatus[filename] && t("upload.deleteFile")}
                                        {deletionStatus[filename] == "pending" && t("upload.deletingFile")}
                                        {deletionStatus[filename] == "error" && t("upload.errorDeleting")}
                                        {deletionStatus[filename] == "success" && t("upload.fileDeleted")}
                                    </react_components_1.Button>
                                </div>);
            })}
                    </react_2.Callout>)}
            </div>
        </div>);
};
exports.UploadFile = UploadFile;
