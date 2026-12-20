import sys; sys.path.insert(0, r"C:\Users\Emma\.claude\skills\word-doc-vscode\scripts")
from docx_helpers import *

doc = new_document(theme="blue", landscape=True, margins_in=0.5)
h1(doc, "Build Reports Using AI agent")
para(doc, "Approaches compared by category, connection mechanism, developer profile, output artifacts, license, data governance, pros, cons and a sample output link. Cells marked ⚠️ should be verified against current Microsoft documentation before publishing.")

header = ["Category", "Approach", "Connection mechanism", "Developer profile", "Output artifacts", "License required", "Data governance", "Pros", "Cons", "Sample output"]
rows = [
 ["Build with a coding agent",
  "1. VS Code + MCP → Fabric app",
  "Connect to the Power BI semantic model via Power BI authoring MCP. Use an AI agent to run DAX queries and generate highly advanced visuals. Use Rayfin MCP to deploy the visuals in a Fabric app",
  "Data engineers / Power BI developers",
  "Fabric app with advanced, interactive visuals; local report project files",
  "Fabric capacity (F SKU) or Power BI Premium for the workspace. Pro or PPU for the author. Viewers need Pro, PPU, or an F64+ capacity ⚠️. AI client license (e.g. GitHub Copilot, Claude)",
  "Semantic model metadata and possibly query results are sent to the LLM. Data may go outside the Microsoft tenant, depending on the AI client and LLM provider you connect",
  "Appealing visuals. Fabric apps mean viewers do not need a Power BI Pro license",
  "Backend DAX queries and filtering conditions are not visible. Users only get a front-end app",
  "https://www.microsoft.com/en-us/microsoft-fabric/features/rayfin"],
 ["Build with a coding agent",
  "2. VS Code + MCP → Power BI report",
  "Connect to the Power BI semantic model via Power BI authoring MCP. Use an AI agent to run DAX queries and generate advanced visuals. Publish the visuals to a Power BI report",
  "Data engineers / Power BI developers",
  "Published Power BI report; local report project files (PBIP/PBIR)",
  "Pro or PPU for the author. Viewers need Pro, PPU, or an F64+ capacity. AI client license",
  "Semantic model metadata and possibly query results are sent to the LLM. Data may go outside the Microsoft tenant, depending on the AI client and LLM provider you connect",
  "Appealing visuals",
  "—",
  "To add: screenshot from our own build (no public output sample found)"],
 ["Ask a Fabric data agent",
  "3. Fabric data agent",
  "Create a data agent in a Fabric workspace and add the semantic model as its data source. The agent turns questions into DAX queries and answers in chat",
  "Business users",
  "Chat answers: text, tables and generated DAX. No persistent visuals",
  "Paid Fabric capacity (F2+ or P1+). Copilot and AI tenant settings enabled by an admin. Users need workspace access",
  "Data stored in the Microsoft tenant",
  "Supports ad hoc analysis by business users",
  "Lacks calculation steps. Data quality issues",
  "https://learn.microsoft.com/en-us/fabric/data-science/data-agent-visuals"],
 ["Ask an agent with Fabric connector",
  "4. Foundry agent with Fabric IQ (OneLake Catalog) connector",
  "Create an agent in Microsoft Foundry and add the Fabric IQ (OneLake Catalog) connector. The agent discovers the semantic model, inspects its schema, writes and runs DAX queries itself, answers in chat, and can generate visuals with code",
  "Data engineers",
  "Chat answers with DAX queries and analysis; simple in-chat visuals; advanced static visuals as HTML or PNG files",
  "Azure subscription with a Foundry resource and a deployed model. Fabric capacity (F2+ or P1+) hosting the semantic model",
  "Data stored in the Microsoft tenant or with the AI provider, depending on the model deployment path",
  "Supports ad hoc analysis. Lets the organization control the LLM version and budget",
  "Lacks calculation steps and documentation",
  "https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-create-agent-foundry-iq"],
]
t = table(doc, header, rows, col_widths=[0.75, 0.85, 1.4, 0.8, 1.0, 1.2, 1.0, 0.95, 0.95, 1.1])

def link_cell(cell, url):
    par = cell.paragraphs[0]
    for r in list(par.runs): r._r.getparent().remove(r._r)
    rid = doc.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "0563C1"); rpr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "16"); rpr.append(sz)
    r.append(rpr); tx = OxmlElement("w:t"); tx.text = url; r.append(tx); h.append(r); par._p.append(h)

for row in t.rows[1:]:
    if row.cells[-1].text.startswith('http'): link_cell(row.cells[-1], row.cells[-1].text)


h2(doc, "Notes")
bullets(doc, [
 "Approaches 3 and 4 both need a paid Fabric capacity, so a Fabric trial or Pro-only workspace won't be enough.",
 "Approaches 1 and 2 differ mainly in who can view the result. Viewers need a license in most cases, unless the workspace is on F64 or higher.",
 "⚠️ marks cells to confirm against current Microsoft docs.",
])
save(doc, r"C:\Users\Emma\Documents\how-to\Semantic model mapping by approach.docx")
