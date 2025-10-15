"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.useHistoryManager = void 0;
var react_1 = require("react");
var None_1 = require("../HistoryProviders/None");
var IndexedDB_1 = require("../HistoryProviders/IndexedDB");
var CosmosDB_1 = require("../HistoryProviders/CosmosDB");
var useHistoryManager = function (provider) {
    var providerInstance = (0, react_1.useMemo)(function () {
        switch (provider) {
            case "indexedDB" /* HistoryProviderOptions.IndexedDB */:
                return new IndexedDB_1.IndexedDBProvider("chat-database", "chat-history");
            case "cosmosDB" /* HistoryProviderOptions.CosmosDB */:
                return new CosmosDB_1.CosmosDBProvider();
            case "none" /* HistoryProviderOptions.None */:
            default:
                return new None_1.NoneProvider();
        }
    }, [provider]);
    return providerInstance;
};
exports.useHistoryManager = useHistoryManager;
