# Summary

This documents my general software engineering default preferences

# Archectural general perferences

- Prefer to to use MCV design (model control view) but keep business logic in its own servce/helper/utils
- Perfer library/moduels with
    - Value-sematic classes for data blocks
    - and Util classes for business logic blocks
- Follow the design-patterns and design-principles
- Avoid the anti-patterns

# Function general perferences

- Perfer to code functions using:
    - fail-fast preflight checks
    - a flat core flow, cleanup, and a clear return.
        - Run required work first.
        - Return early when optional work doesn’t apply.
        - Give optional operations a named function.

# Coding pattern to perfer

## view (UI)
    - Purpose: to render data into a UI view for huamn interation
    - Rules:
        - Thin layers
        - Minual business logic
        - Cached if needed but cache is not the "true data", caches should invalid and refresh from actual data source
        - Perform basic http/form data valiation and security checks before form submissions
    - Operations
        - Renders results
        - Collects edits
        - Keep interactive state

## view (API)
    - Purpose: To presnt a curl/agent/api endpoint(s) for the service
    - Rules
        - For a value-semantic class or model use standard CRUD restful interace
        - For manipulator or utils class perfer GET to populate defaults and POST with a json body to sumbit action
        - This is basicaly a thin layer over the controller to make the end point registered to the public
    - Psudocode:
      - capture data route to controller

## Controller
    - Purpose:
        - To coordiante the flow of control between view/models/services.
        - To handle HTTP protocal gasketing of the system
    - Rules:
        - Apply sane security and validation checking
            - Before it performing any action or using data:
                - Each step is required have done validation of its required parameters, that has not already been be validated before
    - Psudocode:
        1) LOGGING OPEN PHASE
            - open the logging/benchmarking the request as required
        2) BASIC REQUEST PREFLIGHT PHASE
           - Check request framing, required parameters, basic types, and identifier syntax.
        2) AUTHENTICATION and OWNERSHIP Phase
            - run minual valiation/resolution of the require data needed to authorize (perfer secure-by-query)
            - chech ownership/persmissions (ie admin or onwer of the data) if required
            - catch actual errors and log them but to an unk nown user return the blanket 403 response on fail
        3) VALIDATION PHASE
            - perfer a fail-early and pre-fight validation before taking any furter actions
            - on validation failure report the actual 4xx or 5xx error codes
            - on validation pass
        4. STATE SAFETY PHASE
            - Check idempotency where required.
            - Replay a completed result or reject token reuse as the contract directs.
            - If needed acquire a mutation lease or verify the caller's lease or database locks.
        5. FLOW CONTROL AND DISPATCH PHASE
            - Select a business utility, worker, or service using the operation’s routing rules (if needed).
            - Dispatch/call/queue or forward(as needed) the admitted request to the service/businness logic helper/model.
                - The service will resolve its defaults and validates the proposed state - do not use null-shotgun antipattern to "fix" defaults
                - The service will check its write integrity inside the transaction - do not cut-and-paste deep validation logic
                - use dispatch and async workers with care and only when needed as they often break user expectations
                - The operation’s contract defines when to respond: when work is accepted or when it is complete.
                - For background work, acknowledge acceptance after dispatch and define how the caller learns the final outcome, such as a callback or an observable job status.
        6. OUTCOME AND CLEANUP PHASE
            - Finalize the idempotency outcome where applicable.
            - Release any lease the controller acquired, including on failure or cancellation.
        7. HTTP RESPONSE PHASE
            - Serialize the resultfor http
            - Translate the internal typed error/expections into a safe HTTP error responses.
        8. LOGGING CLOSE
            - Record the response outcome and elapsed time, if configured.

## Model/Data storage
    - Purpose: Represent state either durable or tempory
    - Rules:
        - Own queries
        - database constraints
        - atomic updates
        - operates with the transaction/lease system as needed

## Gaskets or Gateway
    - Purpose: To expose an internal API/interface as a public API/interface
    - Rules:
        - thin with minual over head
    - Psudocode:
        1) Authenticates the caller,
        2) applies access requirements
        3) forwards the request (with trusted caller context).

## Library, Module or Service
    - Purpose:
        - To perform business logic, algothim or other functioanl operations on the data
        - Owns the business operation.
    - Rules:
        - Resolves defaults once,
        - use pre-flight valudation.
            - validates the proposed state beofre acting.
        - use fail-fast design
            - Act to compleation
            - requiread actions, first optional actions last:
                - return early when needed optional actions are not active DO NOT if block and skip to the end of the function
                - if multiple optional actions are possible that is NOT a block of code that is a sub-function that is called
        - do not use deep if logic
            - flattern error checks and use return early rather than deep if blocks
