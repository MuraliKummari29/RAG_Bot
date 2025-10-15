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
exports.IndexedDBProvider = void 0;
var idb_1 = require("idb");
var IndexedDBProvider = /** @class */ (function () {
    function IndexedDBProvider(dbName, storeName) {
        this.getProviderName = function () { return "indexedDB" /* HistoryProviderOptions.IndexedDB */; };
        this.dbPromise = null;
        this.isCusorEnd = false;
        this.dbName = dbName;
        this.storeName = storeName;
        this.cursorKey = undefined;
        this.isCusorEnd = false;
    }
    IndexedDBProvider.prototype.init = function () {
        return __awaiter(this, void 0, void 0, function () {
            var storeName;
            return __generator(this, function (_a) {
                storeName = this.storeName;
                if (!this.dbPromise) {
                    this.dbPromise = (0, idb_1.openDB)(this.dbName, 1, {
                        upgrade: function (db) {
                            if (!db.objectStoreNames.contains(storeName)) {
                                var store = db.createObjectStore(storeName, { keyPath: "id" });
                                store.createIndex("timestamp", "timestamp");
                            }
                        }
                    });
                }
                return [2 /*return*/, this.dbPromise];
            });
        });
    };
    IndexedDBProvider.prototype.resetContinuationToken = function () {
        this.cursorKey = undefined;
        this.isCusorEnd = false;
    };
    IndexedDBProvider.prototype.getNextItems = function (count) {
        return __awaiter(this, void 0, void 0, function () {
            var db, tx, store, index, cursor, _a, loadedItems, i;
            return __generator(this, function (_b) {
                switch (_b.label) {
                    case 0: return [4 /*yield*/, this.init()];
                    case 1:
                        db = _b.sent();
                        tx = db.transaction(this.storeName, "readonly");
                        store = tx.objectStore(this.storeName);
                        index = store.index("timestamp");
                        // return empty array if cursor is already at the end
                        if (this.isCusorEnd) {
                            return [2 /*return*/, []];
                        }
                        if (!this.cursorKey) return [3 /*break*/, 3];
                        return [4 /*yield*/, index.openCursor(IDBKeyRange.upperBound(this.cursorKey), "prev")];
                    case 2:
                        _a = _b.sent();
                        return [3 /*break*/, 5];
                    case 3: return [4 /*yield*/, index.openCursor(null, "prev")];
                    case 4:
                        _a = _b.sent();
                        _b.label = 5;
                    case 5:
                        cursor = _a;
                        // return empty array means no more history or no data. set isCursorEnd to true and return empty array
                        if (!cursor) {
                            this.isCusorEnd = true;
                            return [2 /*return*/, []];
                        }
                        loadedItems = [];
                        i = 0;
                        _b.label = 6;
                    case 6:
                        if (!(i < count && cursor)) return [3 /*break*/, 9];
                        loadedItems.push(cursor.value);
                        return [4 /*yield*/, cursor.continue()];
                    case 7:
                        cursor = _b.sent();
                        _b.label = 8;
                    case 8:
                        i++;
                        return [3 /*break*/, 6];
                    case 9:
                        // set isCursorEnd to true if cursor is null
                        if (!cursor) {
                            this.isCusorEnd = true;
                        }
                        // update cursorKey
                        this.cursorKey = cursor === null || cursor === void 0 ? void 0 : cursor.key;
                        return [2 /*return*/, loadedItems];
                }
            });
        });
    };
    IndexedDBProvider.prototype.addItem = function (id, answers) {
        return __awaiter(this, void 0, void 0, function () {
            var timestamp, db, tx, current, title;
            return __generator(this, function (_a) {
                switch (_a.label) {
                    case 0:
                        timestamp = new Date().getTime();
                        return [4 /*yield*/, this.init()];
                    case 1:
                        db = _a.sent();
                        tx = db.transaction(this.storeName, "readwrite");
                        return [4 /*yield*/, tx.objectStore(this.storeName).get(id)];
                    case 2:
                        current = _a.sent();
                        if (!current) return [3 /*break*/, 4];
                        return [4 /*yield*/, tx.objectStore(this.storeName).put(__assign(__assign({}, current), { id: id, timestamp: timestamp, answers: answers }))];
                    case 3:
                        _a.sent();
                        return [3 /*break*/, 6];
                    case 4:
                        title = answers[0][0].length > 50 ? answers[0][0].substring(0, 50) + "..." : answers[0][0];
                        return [4 /*yield*/, tx.objectStore(this.storeName).add({ id: id, title: title, timestamp: timestamp, answers: answers })];
                    case 5:
                        _a.sent();
                        _a.label = 6;
                    case 6: return [4 /*yield*/, tx.done];
                    case 7:
                        _a.sent();
                        return [2 /*return*/];
                }
            });
        });
    };
    IndexedDBProvider.prototype.getItem = function (id) {
        return __awaiter(this, void 0, void 0, function () {
            var db, tx, item;
            return __generator(this, function (_a) {
                switch (_a.label) {
                    case 0: return [4 /*yield*/, this.init()];
                    case 1:
                        db = _a.sent();
                        tx = db.transaction(this.storeName, "readonly");
                        return [4 /*yield*/, tx.objectStore(this.storeName).get(id)];
                    case 2:
                        item = _a.sent();
                        return [2 /*return*/, item ? item.answers : null];
                }
            });
        });
    };
    IndexedDBProvider.prototype.deleteItem = function (id) {
        return __awaiter(this, void 0, void 0, function () {
            var db;
            return __generator(this, function (_a) {
                switch (_a.label) {
                    case 0: return [4 /*yield*/, this.init()];
                    case 1:
                        db = _a.sent();
                        return [4 /*yield*/, db.delete(this.storeName, id)];
                    case 2:
                        _a.sent();
                        return [2 /*return*/];
                }
            });
        });
    };
    return IndexedDBProvider;
}());
exports.IndexedDBProvider = IndexedDBProvider;
