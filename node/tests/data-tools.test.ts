import fs from "fs";
import os from "os";
import path from "path";
import type { ServerInstance } from "../src/common";
import { registerDataTools } from "../src/tools/data-tools";
import { getAnalyticsClient } from "../src/utils/apiUtil";

jest.mock("../src/utils/apiUtil", () => ({
    config: { ORGID: "test-org" },
    getAnalyticsClient: jest.fn(),
}));

jest.mock("../src/utils/data-util", () => ({
    ...jest.requireActual("../src/utils/data-util"),
    QUERY_DATA_ROW_LIMIT: 2,
}));

describe("queryData CSV output", () => {
    let exportRoot: string;

    beforeEach(() => {
        exportRoot = fs.mkdtempSync(path.join(os.tmpdir(), "query-data-test-"));
        jest.replaceProperty(process, "env", { ...process.env, ALLOWED_FILE_ROOT: exportRoot });
        jest.spyOn(console, "error").mockImplementation(() => {});
    });

    afterEach(() => {
        jest.restoreAllMocks();
        fs.rmSync(exportRoot, { recursive: true, force: true });
    });

    async function queryData(csv: string) {
        const bulk = {
            initiateBulkExportUsingSQL: jest.fn().mockResolvedValue("test-job"),
            getExportJobDetails: jest.fn().mockResolvedValue({ jobCode: "1004" }),
            exportBulkData: jest.fn(async (_jobId: string, filePath: string) => {
                fs.writeFileSync(filePath, csv);
            }),
        };
        jest.mocked(getAnalyticsClient).mockReturnValue({
            getBulkInstance: jest.fn().mockReturnValue(bulk),
        } as unknown as ReturnType<typeof getAnalyticsClient>);

        const registerTool = jest.fn();
        registerDataTools({ registerTool } as unknown as ServerInstance);
        const [, , handler] = registerTool.mock.calls.find(([name]) => name === "queryData")!;
        const result = await handler({ workspaceId: "test-workspace", sqlQuery: "SELECT name FROM companies" });
        const { text } = result.content[0];
        return JSON.parse(text.slice(text.lastIndexOf("\n") + 1));
    }

    test("keeps quoted commas in headers and cells", async () => {
        expect(await queryData('"Company, Inc.",City\n"Acme, Inc.",Pune\n')).toEqual({
            columns: ["Company, Inc.", "City"],
            rows: [["Acme, Inc.", "Pune"]],
        });
    });

    test("removes CRLF record separators from headers and cells", async () => {
        expect(await queryData("Company,City\r\nAcme,Pune\r\nExample,Chennai\r\n")).toEqual({
            columns: ["Company", "City"],
            rows: [["Acme", "Pune"], ["Example", "Chennai"]],
        });
    });

    test("preserves a newline inside a quoted cell", async () => {
        expect(await queryData('Company,Notes\nAcme,"First line\nSecond line"')).toEqual({
            columns: ["Company", "Notes"],
            rows: [["Acme", "First line\nSecond line"]],
        });
    });

    test("unescapes doubled quotes inside a quoted cell", async () => {
        expect(await queryData('Company,Notes\nAcme,"Said ""hello"""\n')).toEqual({
            columns: ["Company", "Notes"],
            rows: [["Acme", 'Said "hello"']],
        });
    });

    test("caps parsed records when a quoted cell spans multiple lines", async () => {
        expect(await queryData('Company,Notes\nAcme,"First\nSecond"\nExample,Included\nOther,Excluded\n')).toEqual({
            columns: ["Company", "Notes"],
            rows: [["Acme", "First\nSecond"], ["Example", "Included"]],
        });
    });

    test("preserves a quoted empty cell and skips a blank line at a cap of two", async () => {
        expect(await queryData('Name\r\n""\r\n\r\nAlice\r\n')).toEqual({
            columns: ["Name"],
            rows: [[""], ["Alice"]],
        });
    });

    test("drops a byte order mark and trailing blank lines", async () => {
        expect(await queryData("\uFEFFCompany,City\nAcme,Pune\n\n\n")).toEqual({
            columns: ["Company", "City"],
            rows: [["Acme", "Pune"]],
        });
    });
});
