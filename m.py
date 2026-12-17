
Meeting notes
Objective
Complete agent development and backend-to-agent contracts over the next two to two and a half weeks, while progressing non-AOP infrastructure. Use the shared implementation patterns and PRP as the current guide; obtain and review the low-level design (LLD) with Manohar.
Key decisions
Agent implementation

- Review existing agents against the shared patterns and simplify where possible. Document proposed architectural changes for review.
- Move toward dedicated SKILL.md files for agents, including their references. Apply the approach to completed agents progressively and use it for new agents. Skills were considered especially useful for the cross-gate red-team agent.
- Keep the red-team agent stateless and lightweight.
- Support paste or typed input as an alternative to consuming an upstream agent’s output. This is reportedly already available for Behavioral Gap and Five Whys; red-team validation is currently the only validation mentioned.
- Use agent-level Dockerfiles containing the relevant agent code and shared components.
- Sumanth will lead agent implementation alignment in Vikneshwaran’s and Manohar’s absence.
- Document each agent’s request and response contracts for review by Vikneshwaran or Manohar as input to the LLD.
Workflow and state

- Users revise drafts in chat. A draft is then released to the workflow and subsequently reviewed and approved.
- DynamoDB stores workflow state and released artifacts. The existing state-management implementation and locks were reported as complete but still need review against the shared pattern.
- Scope state and locks to allow parallel Five Whys runs for different gaps while preventing conflicting runs for the same scope.
- A flexible orchestrator is needed because the seven steps may not be continuous. Only three continuous steps are currently understood.
- Trigger agent background work within the agent runtime; Sumanth said this is implemented but still needs testing and pushing.
Memory and streaming

- AgentCore Memory is already being used through a manually created resource. CDK provisioning is needed before switching to the provisioned resource.
- Memory loading and saving should be integrated into the agent workflow. The current implementation uses manual push and pull; S3 and AgentCore Memory are available as options.
- Memory provisioning was discussed with episodic and summarization strategies. Irfan has a story for memory creation.
- The in-memory event queue is acceptable for the pilot, subject to its memory limits. SQS may be considered for a later MVP if needed; it is not currently required.
- Stable streaming and event management remain areas for validation. Node-level events or turn-oriented events may be used, with improvements made incrementally.
Infrastructure and delivery

- Use Secrets Manager or SSM for secrets and configuration rather than introducing AgentCore Identity for this purpose.
- Provision required non-AOP infrastructure, including encrypted DynamoDB, AgentCore Memory, runtime, model and storage resources.
- AOP onboarding is in progress. Runtime deployment is expected to move from the runtime stack to an AOP service catalog product once onboarding is complete.
- Use LangSmith primarily for tracing for now; workspace access remains pending.
- Track work in Planner until Jira becomes available.
Backend and integration

- Umesh will review the backend API walkthrough and implement request and response contracts and the FastAPI-compatible Lambda backend.
- The proposed turn flow is: backend Lambda sends a turn to the selected agent runtime; the runtime performs the workflow, records intermediate state and streams results back. Subsequent turns use the same session ID.
- User and final messages are intended to be stored in backend DynamoDB for chat history.
- Complete unit and smoke tests; run integration tests in the development environment.
- Application security review is a separate process from code-quality and vulnerability scans and needs to be initiated.
Feedback

- Draft reviews currently use a five-star scale in the UI. Manohar requested a 10-point rating and a screenshot or screen dump of the entered feedback.
- Ratings can be stored in DynamoDB. The purpose and storage approach for screenshots still need clarification.
Actions

Action	Owner
Contact Manohar about the LLD	Vikneshwaran
Lead agent pattern alignment and support the team during Vikneshwaran’s absence	Sumanth
Review agent memory, DynamoDB state management and implementation against shared patterns	Sumanth and agent team; Vikneshwaran to review
Provision AgentCore Memory and other assigned infrastructure through CDK	Irfan / infrastructure team
Review backend API documentation and implement contracts and APIs, starting with the highest-priority items	Umesh
Test and push runtime background-task changes	Sumanth
Progress AOP onboarding and integration planning	Vikneshwaran / AOP team
Split Manohar’s existing Planner items and add high-level tasks from this discussion, initially unassigned	All team members
Review, refine and assign the next two weeks’ tasks	Vikneshwaran and team

Open items

- Confirm the LLD and resolve any differences between it and the current implementation patterns.
- Define the final streaming event contract and assess in-memory queue limits.
- Confirm the orchestrator’s scope and routing for non-continuous steps.
- Clarify screenshot requirements for feedback.
- Complete AOP onboarding, LangSmith access and the application security review.






****************************

  

Hi frontend team,

Please find the latest Turn API request and response contract below:

Create a Session

POST /api/spaces/{space_id}/steps/{key}/sessions
Authorization: Bearer <token>
Content-Type: application/json

{
  "evidence_ids": ["file-1", "file-2"]
}

Response

{
  "session_id": "session-1",
  "step": "gaps",
  "agent": "behavior_gap"
}

Send a Turn

POST /api/spaces/{space_id}/sessions/{session_id}/turns
Authorization: Bearer <token>
Content-Type: application/json
Accept: text/event-stream

{
  "kind": "revise",
  "message": "Tighten gap 2",
  "evidence_ids": ["file-1", "file-2"]
}

Streaming Response

event: turn.accepted
data: {"session_id":"session-1","turn_id":"turn-1","job_id":"job-1","agent":"behavior_gap"}

event: status
data: {"seq":1,"type":"status","data":{"text":"Reading sources"}}

event: turn.done
data: {"seq":2,"type":"turn.done","data":{"state":"succeeded"}}

GET /api/spaces/{space_id}/jobs/{job_id}/progress?agent=behavior_gap
Authorization: Bearer <token>

{
  "turn_id": "turn-1",
  "state": "running",
  "phase": "Starting",
  "done": false,
  "message": null,
  "revision_id": null
}











  
