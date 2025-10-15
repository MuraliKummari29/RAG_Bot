"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.AgentPlan = void 0;
var react_1 = require("react");
var TokenUsageGraph_1 = require("./TokenUsageGraph");
var react_syntax_highlighter_1 = require("react-syntax-highlighter");
var json_1 = require("react-syntax-highlighter/dist/esm/languages/hljs/json");
var AnalysisPanel_module_css_1 = require("./AnalysisPanel.module.css");
react_syntax_highlighter_1.Light.registerLanguage("json", json_1.default);
var AgentPlan = function (_a) {
    var query_plan = _a.query_plan, description = _a.description;
    // find the planning step
    var planning = query_plan.find(function (step) { return step.type === "modelQueryPlanning"; });
    // collect all search query steps
    var queries = query_plan.filter(function (step) { return step.type === "searchIndex"; });
    return (<div>
            {planning && (<TokenUsageGraph_1.TokenUsageGraph tokenUsage={{
                prompt_tokens: planning.input_tokens,
                completion_tokens: planning.output_tokens,
                reasoning_tokens: 0,
                total_tokens: planning.input_tokens + planning.output_tokens
            }}/>)}

            <div className={AnalysisPanel_module_css_1.default.header}>Subqueries</div>
            {queries.length > 0 && (<table className={AnalysisPanel_module_css_1.default.subqueriesTable}>
                    <thead>
                        <tr>
                            <th>Subquery</th>
                            <th>Total Result Count</th>
                            <th>Elapsed MS</th>
                        </tr>
                    </thead>
                    <tbody>
                        {queries.map(function (q) { return (<tr key={q.id}>
                                <td>{q.search_index_arguments.search}</td>
                                <td>{q.count}</td>
                                <td>{q.elapsed_ms}</td>
                            </tr>); })}
                    </tbody>
                </table>)}
        </div>);
};
exports.AgentPlan = AgentPlan;
