"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.parseSupportingContentItem = parseSupportingContentItem;
var dompurify_1 = require("dompurify");
function parseSupportingContentItem(item) {
    // Assumes the item starts with the file name followed by : and the content.
    // Example: "sdp_corporate.pdf: this is the content that follows".
    var parts = item.split(": ");
    var title = parts[0];
    var content = dompurify_1.default.sanitize(parts.slice(1).join(": "));
    return {
        title: title,
        content: content
    };
}
