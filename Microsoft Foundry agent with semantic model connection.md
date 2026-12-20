# Set up a Microsoft Foundry agent for a Power BI semantic model

Dec 19, 2026

## Overview

A Foundry agent answers plain-language questions about a Power BI semantic model by calling the Fabric IQ (OneLake Catalog) tool, which reads the model’s schema and runs read-only DAX queries as the signed-in user. The working setup: a Foundry project in the same Microsoft Entra tenant as Power BI, a deployed chat model, the Fabric IQ tool on an endorsed semantic model, and one account that has access to both Foundry and the Fabric workspace.

| Component | Value in this setup |
| --- | --- |
| Tenant | Default Directory (tenant.onmicrosoft.com) |
| Subscription / resource group | \<subscription> / \<resource-group> |
| Foundry resource / project | \<foundry-resource> / \<foundry-project> (Sweden Central) |
| Working account | user@tenant.onmicrosoft.com (work account) |
| Fabric workspace / model | stock\_analysis2026 / stock\_analysis\_model (Fabric trial capacity, West Europe) |
| Agent tool | Fabric IQ (OneLake Catalog), default authentication |

*Diagram: The agent queries the semantic model as the signed-in user (how a question reaches the semantic model)*

One account must pass both checks: the Foundry role to run the agent, and Read + Build on the model for the query.

## Prerequisites

Check these before starting; each one blocked the setup at some point.

- [ ] A paid Azure subscription (pay-as-you-go or Microsoft Customer Agreement). Free trial, student and sponsorship subscriptions can’t deploy Claude models.
- [ ] A Foundry project in a region that offers the model you want. Claude in Foundry is offered in East US 2 and Sweden Central.
- [ ] The Power BI / Fabric workspace in the same Microsoft Entra tenant as the Foundry project.
- [ ] One work account (not a personal Gmail guest) that will build and use the agent, with access to the semantic model.
- [ ] A Fabric licence for every person who queries the model through the agent.
- [ ] Fabric admin access, to change tenant settings and endorse the model.

## Step 1: Create the Foundry project and deploy a model

Create the project as the account that will own and use the agent, then deploy one chat model and request quota for it.

1. Go to ai.azure.com and sign in with the work account.
2. Click the project name in the top-left corner, then **Create new project** (or **Create project** on the All resources page).
3. Choose the subscription, resource group and region (Sweden Central or East US 2 for Claude), then create.
4. Go to **Models** (or **Discover > Models**), pick the model and click **Deploy**. For Claude choose **Global Standard**, hosted on Azure.
5. If the model needs quota, submit the quota request form. For Claude it is **16.(Anthropic) Global Standard Quota**; 1 capacity unit = 1,000 tokens per minute (TPM). Quota is a rate ceiling, not a charge: you pay only for tokens used.
6. After deployment, open the deployment and raise **Tokens per Minute Rate Limit** up to your approved quota.

Each model deployment has its own TPM limit. Models already available without a request (for example Kimi-K3.1-Pro) can be used for testing while Claude quota is pending.

## Step 2: Give permissions

The agent’s account needs Foundry roles in Azure and access to the model in Power BI. Creating a project does not by itself give the creator these roles, and two accounts made from the same email are separate identities: permissions on one do not carry over.

**Azure roles (assigned by a subscription Owner)**

1. Sign in to portal.azure.com as the subscription Owner.
2. Open **&#60;resource-group> > \<foundry-resource> > Access control (IAM) > + Add > Add role assignment**.
3. On **Role**, pick **Foundry User**, then **Next**.
4. On **Members**, click **+ Select members**, search by the full sign-in address (user@tenant.onmicrosoft.com) and select it. The list may show the account’s contact email instead of the sign-in address.
5. **Review + assign**. Repeat with **Foundry Project Manager**, which is needed to create tool connections.
6. Wait 5–10 minutes, then sign out of ai.azure.com and back in.

| Role | Lets the person |
| --- | --- |
| Foundry User | Build and test agents, use deployed models |
| Foundry Project Manager | All of the above, create connections, give Foundry User to others |
| Owner | Everything, including role assignments and billing changes |

Assign at the resource scope to cover every project under it, or at the project scope to cover one project.

**Power BI access**

- In app.powerbi.com, give each user **Read and Build** on the semantic model, or a workspace role (Member or Admin), and a Fabric licence.
- To share the agent with someone outside the tenant, first invite them in **Microsoft Entra ID > Users > + New user > Invite external user**, then assign roles as above.

**Check who you are signed in as**: click the profile picture in Foundry. A name with `#EXT#` is a guest account and usually lacks Power BI access.

## Step 3: Prepare the semantic model

The model appears in Foundry’s OneLake Catalog only after it is endorsed; OneLake integration should also be on.

1. **Endorse the model.** In app.powerbi.com open the semantic model’s **Settings > Endorsement** and mark it **Promoted** (or Certified, if your admin allows). Unendorsed models did not appear in the picker.
2. **Turn on OneLake integration.** Semantic model **Settings > OneLake integration > On**, then refresh the model once. Microsoft notes that semantic model discovery can return 404 when this is off.
3. **Place the workspace in a full-Fabric region.** Fabric IQ isn’t available where Power BI is the only workload. West Europe works.
4. **Make the model easy to query.** Hide unused tables and columns, add descriptions and synonyms, and add verified answers for common questions (Prep data for AI). A smaller schema means fewer tokens per question and better DAX.

The Power BI MCP tenant setting (**Users can use the Power BI Model Context Protocol server endpoint**) is needed only for the hosted Power BI MCP servers, not for Fabric IQ.

## Step 4: Connect the semantic model tool (Fabric IQ)

Use the built-in Fabric IQ (OneLake Catalog) tool with its default authentication, created while signed in as the account that has Power BI access.

1. In Foundry, signed in as the account with Power BI access, open **Tools > Connect a tool**.
2. Choose **Fabric IQ (OneLake Catalog)**, then **Add tool**.
3. Search the catalog for the model (`stock_analysis`) and select it.
4. Keep the default authentication (**OAuth Identity Passthrough**). Don’t switch to Custom OAuth or enter a client ID, secret or scopes.
5. Save. The tool page shows the remote MCP server endpoint, the authentication and **Used in agents** (empty until you attach it).

The tool gives the agent six read-only tools:

| Tool | What it does |
| --- | --- |
| DiscoverArtifacts | Searches reports and semantic models by name |
| ResolveFabricItem | Resolves a pasted Power BI URL or ID to the item and workspace |
| GetReportMetadata | Returns a report’s pages, visuals, filters and its model ID |
| GetSemanticModelSchema | Returns tables, columns, measures, relationships, instructions and verified answers |
| ValueSearch | Finds the exact column and value for a name used in a filter |
| ExecuteQuery | Runs 1–4 DAX queries; 250 rows by default, up to 1,000 |

Connections can’t be edited after creation. To change authentication or scopes, remove the tool from the agent, delete it under **Tools**, and create it again.

## Step 5: Configure and test the agent

Attach the tool once, give the agent short instructions, and test with a plain “hi” before a data question.

1. On the tool page click **Use in an agent** and choose the agent (or in the agent: **Tools > Add**). Add it once only; each Add creates another copy.
2. Remove tools the agent doesn’t need, such as **Web search**, and any old or broken toolbox. A toolbox version can’t be changed, so a toolbox that still points to a deleted tool breaks every chat.
3. Pick the model at the top of the Playground (**Model:**). The tool belongs to the agent, so switching models keeps it.
4. Add instructions, for example: *Use the Fabric IQ tool to answer questions about stock\_analysis\_model in workspace stock\_analysis2026. Call GetSemanticModelSchema once per conversation, prefer existing measures such as \[2-day range\_99%(M)\], return only the rows needed (use TOPN for top-N questions) and keep answers short.*
5. Set the tool’s approval to **Never**. All Fabric IQ tools are read-only, so this is safe.
6. **Save**, start a new chat (the ⊕ icon in the chat panel) and type **hi**. Then ask a data question, such as *What are the top 10 tickers by \[2-day range\_99%(M)\]?* Approve any sign-in or consent prompt as the account with Power BI access.
7. If a run fails, open the **Traces** tab and the failed run to see the real error behind the generic message.

## Troubleshooting

Most failures came from the wrong signed-in account, a broken tool connection, or the Power BI Authoring MCP losing its session.

| Symptom | Cause | Fix |
| --- | --- | --- |
| “You don’t have permission to build agents in this project” | Account lacks Foundry User | Owner assigns Foundry User (and Project Manager) on the resource |
| “Add role assignment” greyed out | Signed-in account isn’t Owner | Sign in as the subscription Owner |
| Model not listed in the Fabric IQ catalog | Model not endorsed | Endorse the model (Promoted) in Power BI |
| HTTP 403 from the semantic model | Foundry signed in as a guest (`#EXT#`) account without Power BI access | Sign in to Foundry as the account with workspace access, or grant the guest Read + Build |
| Every chat fails, even “hi”, with a generic error | Broken tool connection (Custom OAuth settings, or a toolbox pointing to a deleted tool) | Remove tools one by one to find it; delete and recreate the tool with default authentication |
| AADSTS7000215 invalid client secret | The Secret ID was pasted instead of the secret Value | Create a new secret and copy the **Value** |
| “Connection not found” after a successful connect | Power BI Authoring MCP needs the `mcp-Session-Id` header, which Foundry doesn’t keep | Use Fabric IQ for Q\&A; keep the Authoring MCP for VS Code / GitHub Copilot |
| Approval prompt on every tool call | Approval defaults to Always | Set approval to Never for read-only tools |
| Tool appears three times | Added more than once | Remove the copies, keep one, Save |
| 429 / token limit reached | TPM quota used up | See Tokens and cost tips |

## Tokens and cost tips

The schema call and the growing chat history use most tokens, so cut those before asking for more quota.

- **New chat per question**: the whole history is resent on every turn.
- **Remove Web search** and duplicate tools: every tool adds text to each request.
- **Shrink the schema**: hide unused tables and columns in the model.
- **Return few rows**: instruct the agent to use TOPN and existing measures.
- **Find the heavy step**: the **Traces** tab shows tokens per step.
- **More quota**: TPM is set per model deployment; raise the deployment slider to the approved quota, then request more through the model’s quota form. TPM resets every minute.
- **Budget alert**: in the Azure portal, **Cost Management > Budgets > + Add**, with an email alert at 80%.

As an example of price, Claude Sonnet 5.5 in Foundry lists $2 per million input tokens and $10 per million output tokens (Global Standard). A typical question with a 50,000–75,000-token schema round costs roughly $0.05–$0.20; this is an estimate, and actual cost depends mostly on the schema size.
