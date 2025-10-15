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
exports.getHeaders = getHeaders;
exports.configApi = configApi;
exports.askApi = askApi;
exports.chatApi = chatApi;
exports.getSpeechApi = getSpeechApi;
exports.getCitationFilePath = getCitationFilePath;
exports.uploadFileApi = uploadFileApi;
exports.deleteUploadedFileApi = deleteUploadedFileApi;
exports.listUploadedFilesApi = listUploadedFilesApi;
exports.postChatHistoryApi = postChatHistoryApi;
exports.getChatHistoryListApi = getChatHistoryListApi;
exports.getChatHistoryApi = getChatHistoryApi;
exports.deleteChatHistoryApi = deleteChatHistoryApi;
var BACKEND_URI = "";
var authConfig_1 = require("../authConfig");
function getHeaders(idToken) {
    return __awaiter(this, void 0, void 0, function () {
        return __generator(this, function (_a) {
            // If using login and not using app services, add the id token of the logged in account as the authorization
            if (authConfig_1.useLogin && !authConfig_1.isUsingAppServicesLogin) {
                if (idToken) {
                    return [2 /*return*/, { Authorization: "Bearer ".concat(idToken) }];
                }
            }
            return [2 /*return*/, {}];
        });
    });
}
function configApi() {
    return __awaiter(this, void 0, void 0, function () {
        var response;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, fetch("".concat(BACKEND_URI, "/config"), {
                        method: "GET"
                    })];
                case 1:
                    response = _a.sent();
                    return [4 /*yield*/, response.json()];
                case 2: return [2 /*return*/, (_a.sent())];
            }
        });
    });
}
function askApi(request, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var headers, response, parsedResponse;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, getHeaders(idToken)];
                case 1:
                    headers = _a.sent();
                    return [4 /*yield*/, fetch("".concat(BACKEND_URI, "/ask"), {
                            method: "POST",
                            headers: __assign(__assign({}, headers), { "Content-Type": "application/json" }),
                            body: JSON.stringify(request)
                        })];
                case 2:
                    response = _a.sent();
                    if (response.status > 299 || !response.ok) {
                        throw Error("Request failed with status ".concat(response.status));
                    }
                    return [4 /*yield*/, response.json()];
                case 3:
                    parsedResponse = _a.sent();
                    if (parsedResponse.error) {
                        throw Error(parsedResponse.error);
                    }
                    return [2 /*return*/, parsedResponse];
            }
        });
    });
}
function chatApi(request, shouldStream, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var url, headers;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0:
                    url = "".concat(BACKEND_URI, "/chat");
                    if (shouldStream) {
                        url += "/stream";
                    }
                    return [4 /*yield*/, getHeaders(idToken)];
                case 1:
                    headers = _a.sent();
                    return [4 /*yield*/, fetch(url, {
                            method: "POST",
                            headers: __assign(__assign({}, headers), { "Content-Type": "application/json" }),
                            body: JSON.stringify(request)
                        })];
                case 2: return [2 /*return*/, _a.sent()];
            }
        });
    });
}
function getSpeechApi(text) {
    return __awaiter(this, void 0, void 0, function () {
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, fetch("/speech", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({
                            text: text
                        })
                    })
                        .then(function (response) {
                        if (response.status == 200) {
                            return response.blob();
                        }
                        else if (response.status == 400) {
                            console.log("Speech synthesis is not enabled.");
                            return null;
                        }
                        else {
                            console.error("Unable to get speech synthesis.");
                            return null;
                        }
                    })
                        .then(function (blob) { return (blob ? URL.createObjectURL(blob) : null); })];
                case 1: return [2 /*return*/, _a.sent()];
            }
        });
    });
}
function getCitationFilePath(citation) {
    // If there are parentheses at end of citation, remove part in parentheses
    var cleanedCitation = citation.replace(/\s*\(.*?\)\s*$/, "").trim();
    return "".concat(BACKEND_URI, "/content/").concat(cleanedCitation);
}
function uploadFileApi(request, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var response, _a, _b, dataResponse;
        var _c;
        return __generator(this, function (_d) {
            switch (_d.label) {
                case 0:
                    _a = fetch;
                    _b = ["/upload"];
                    _c = {
                        method: "POST"
                    };
                    return [4 /*yield*/, getHeaders(idToken)];
                case 1: return [4 /*yield*/, _a.apply(void 0, _b.concat([(_c.headers = _d.sent(),
                            _c.body = request,
                            _c)]))];
                case 2:
                    response = _d.sent();
                    if (!response.ok) {
                        throw new Error("Uploading files failed: ".concat(response.statusText));
                    }
                    return [4 /*yield*/, response.json()];
                case 3:
                    dataResponse = _d.sent();
                    return [2 /*return*/, dataResponse];
            }
        });
    });
}
function deleteUploadedFileApi(filename, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var headers, response, dataResponse;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, getHeaders(idToken)];
                case 1:
                    headers = _a.sent();
                    return [4 /*yield*/, fetch("/delete_uploaded", {
                            method: "POST",
                            headers: __assign(__assign({}, headers), { "Content-Type": "application/json" }),
                            body: JSON.stringify({ filename: filename })
                        })];
                case 2:
                    response = _a.sent();
                    if (!response.ok) {
                        throw new Error("Deleting file failed: ".concat(response.statusText));
                    }
                    return [4 /*yield*/, response.json()];
                case 3:
                    dataResponse = _a.sent();
                    return [2 /*return*/, dataResponse];
            }
        });
    });
}
function listUploadedFilesApi(idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var response, _a, _b, dataResponse;
        var _c;
        return __generator(this, function (_d) {
            switch (_d.label) {
                case 0:
                    _a = fetch;
                    _b = ["/list_uploaded"];
                    _c = {
                        method: "GET"
                    };
                    return [4 /*yield*/, getHeaders(idToken)];
                case 1: return [4 /*yield*/, _a.apply(void 0, _b.concat([(_c.headers = _d.sent(),
                            _c)]))];
                case 2:
                    response = _d.sent();
                    if (!response.ok) {
                        throw new Error("Listing files failed: ".concat(response.statusText));
                    }
                    return [4 /*yield*/, response.json()];
                case 3:
                    dataResponse = _d.sent();
                    return [2 /*return*/, dataResponse];
            }
        });
    });
}
function postChatHistoryApi(item, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var headers, response, dataResponse;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, getHeaders(idToken)];
                case 1:
                    headers = _a.sent();
                    return [4 /*yield*/, fetch("/chat_history", {
                            method: "POST",
                            headers: __assign(__assign({}, headers), { "Content-Type": "application/json" }),
                            body: JSON.stringify(item)
                        })];
                case 2:
                    response = _a.sent();
                    if (!response.ok) {
                        throw new Error("Posting chat history failed: ".concat(response.statusText));
                    }
                    return [4 /*yield*/, response.json()];
                case 3:
                    dataResponse = _a.sent();
                    return [2 /*return*/, dataResponse];
            }
        });
    });
}
function getChatHistoryListApi(count, continuationToken, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var headers, url, response, dataResponse;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, getHeaders(idToken)];
                case 1:
                    headers = _a.sent();
                    url = "".concat(BACKEND_URI, "/chat_history/sessions?count=").concat(count);
                    if (continuationToken) {
                        url += "&continuationToken=".concat(continuationToken);
                    }
                    return [4 /*yield*/, fetch(url.toString(), {
                            method: "GET",
                            headers: __assign(__assign({}, headers), { "Content-Type": "application/json" })
                        })];
                case 2:
                    response = _a.sent();
                    if (!response.ok) {
                        throw new Error("Getting chat histories failed: ".concat(response.statusText));
                    }
                    return [4 /*yield*/, response.json()];
                case 3:
                    dataResponse = _a.sent();
                    return [2 /*return*/, dataResponse];
            }
        });
    });
}
function getChatHistoryApi(id, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var headers, response, dataResponse;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, getHeaders(idToken)];
                case 1:
                    headers = _a.sent();
                    return [4 /*yield*/, fetch("/chat_history/sessions/".concat(id), {
                            method: "GET",
                            headers: __assign(__assign({}, headers), { "Content-Type": "application/json" })
                        })];
                case 2:
                    response = _a.sent();
                    if (!response.ok) {
                        throw new Error("Getting chat history failed: ".concat(response.statusText));
                    }
                    return [4 /*yield*/, response.json()];
                case 3:
                    dataResponse = _a.sent();
                    return [2 /*return*/, dataResponse];
            }
        });
    });
}
function deleteChatHistoryApi(id, idToken) {
    return __awaiter(this, void 0, void 0, function () {
        var headers, response;
        return __generator(this, function (_a) {
            switch (_a.label) {
                case 0: return [4 /*yield*/, getHeaders(idToken)];
                case 1:
                    headers = _a.sent();
                    return [4 /*yield*/, fetch("/chat_history/sessions/".concat(id), {
                            method: "DELETE",
                            headers: __assign(__assign({}, headers), { "Content-Type": "application/json" })
                        })];
                case 2:
                    response = _a.sent();
                    if (!response.ok) {
                        throw new Error("Deleting chat history failed: ".concat(response.statusText));
                    }
                    return [2 /*return*/];
            }
        });
    });
}
