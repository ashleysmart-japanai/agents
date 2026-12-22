# UI design contract

## Prototype before implementation

- Create a static HTML prototype with realistic content for every new or changed user-facing flow.
- Serve the prototype at a browser URL the user can open and try.
- Record explicit user approval of the served prototype before implementing the proposed UI.
- The [chat reference prototype](design/chat-reference.html) is the candidate chat template pending user approval.
- After approval, bind real data into the existing message, proof, clarification, and input slots. Prototype and get approval for changes to those slots or their layout.

## Layout and typography

- Center the chat column and cap its outer width at `768px`, including horizontal gutters.
- Use `24px` horizontal gutters from `640px` viewport width and `16px` gutters below it.
- Use a `4px` spacing base with `4`, `8`, `12`, `16`, `24`, and `32px` steps. Keep adjacent messages `16px` apart.
- Use `24/32px` for the thread title, `16/24px` for message text, `14/20px` for controls, and `12/16px` for metadata.
- Cap user messages at `80%` of the thread width. Allow long words to wrap inside the column.
- Give interactive controls visible keyboard focus and a minimum `44px` target height.

## Components and states

- Use one component system per app. Use the project's existing primitives or adopt shadcn/ui for a compatible React project that has no primitives.
- Reuse one message component with user and assistant variants, one disclosure component, and one inline status component.
- Style production views with shared component variants and design tokens. Do not add inline styles, screen-specific raw CSS, or duplicate message bubble implementations.
- Give each view an empty state with a next action, a loading state, and an inline error state with a recovery action when available.
- Show chat progress beside the active assistant turn. Announce state changes with appropriate live regions and retain the conversation when an error occurs.

## Chat content

- Write the primary assistant answer in conversational language. Show each answer once.
- Never put raw JSON, internal graph labels such as `has the operated by relationship with`, or repeated text blocks in a primary chat bubble.
- Place formal proofs, evidence triples, and revision metadata in a collapsed `Verified Proof` disclosure or expandable drawer. Start collapsed on each new turn.
- Ask clarifying questions inline and keep the reply input in the thread. Keep loading and error feedback inline without modal popups.

## Screenshot gate

- Use Playwright or a browser screenshot CLI to capture the rendered UI at `1280×800` and `390×844` CSS pixels before marking the task complete.
- For chat, capture the thread after a multi-turn exchange with at least two user turns and an assistant reply between them. For other views, capture the changed workflow.
- Open and inspect both image files. Check for overlapping or clipped controls, broken spacing, duplicate text, raw schema strings, and proof or debug content visible in the collapsed state.
- Record the screenshot paths and what you inspected. Fix visual failures and capture fresh screenshots before closing the task.
