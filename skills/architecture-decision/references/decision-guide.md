# Decision guide

## Java
Consider modular monolith versus service extraction, Spring transaction boundaries, persistence ownership, dependency direction and synchronous versus asynchronous integration. Review actual deployment, transaction and build constraints. Do not assume Spring or microservices are required.

## Go
Consider package ownership, interfaces at consumer boundaries where useful, deployment units, context propagation, retry and concurrency behavior. Evaluate actual operational capacity, data ownership and build constraints. Do not mandate interfaces or goroutines without a concrete need.

## Architecture characteristics
Prefer observable outcomes over labels: for example, measure API latency at a stated percentile and load, or test an allowed dependency direction. Where production evidence is absent, propose an experiment instead of inventing results. Revisit decisions when a constraint, quality target or assumption materially changes.

Further reading: Mark Richards and Neal Ford, *Fundamentals of Software Architecture* (O'Reilly, 2020), architectural thinking, characteristics, style selection and decisions. This is original toolkit guidance, not reproduced book content.
