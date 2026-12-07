# Code: SOLID and pattern selection

Read this for the code modes. It covers the five SOLID principles as review cues, the fourteen patterns worth
reaching for (five creational, five structural, four behavioral), how to tell look-alikes apart, and the red
flags that mean a pattern was not earned.

## SOLID as review cues

Each principle is a question to ask of the code. A violation is a finding only when it costs something today or
blocks a change you expect.

| Principle | Cue in the code | Usual fix | Over-correction to avoid |
|---|---|---|---|
| **SRP** Single responsibility | One class changes for unrelated reasons: pricing rules and PDF layout in the same file | Split by reason to change | One class per method; splitting things that always change together |
| **OCP** Open–closed | Adding a variant means editing the same `switch` in several files | One interface, variants behind it, selection in one place | Extension points for variants nobody asked for |
| **LSP** Liskov substitution | A subtype throws, ignores or narrows what the base type promised; callers check `instanceof` | Fix the contract or stop inheriting; compose instead | Deep hierarchies kept alive with special cases |
| **ISP** Interface segregation | Implementers leave methods empty or throw "not supported"; callers depend on methods they never call | Smaller interfaces per client | One-method interfaces for everything |
| **DIP** Dependency inversion | Business logic imports a concrete SDK or database client and constructs it inside | Depend on an interface you own; pass the implementation in (dependency injection) | An interface over every class, including ones with a single implementation forever |

Dependency injection is the cheap, high-value half of DIP: pass the collaborator through the constructor or a
parameter. Tests then swap it without patching globals.

## Creational: who creates the object

| Situation | Pattern | Tell it apart |
|---|---|---|
| One function picks an implementation from a condition | **Simple Factory** (an idiom, not a GoF pattern) | The choice is a conditional in one function. Usually enough. |
| The creation procedure is fixed and subclasses differ in which product they make | **Factory Method** | A creation method is overridden by subclasses; no conditional. |
| Several kinds of objects must be swapped together as one compatible set | **Abstract Factory** | The unit of replacement is a product family (all widgets for one theme, or the real payment gateway and order store in production and both fakes in tests). One choice yields the whole set. |
| Many optional parts; constructor arguments are easy to get wrong in order or combination | **Builder** | Named steps assemble the object. A Director holds a reusable sequence of steps. |
| A new object is a variation of an already-configured one | **Prototype** | Clone the original. Copy mutable state deeply, or the clones share it. |
| The program must have exactly one instance | **Singleton** | Global access hides the dependency and leaks state between tests. Prefer: create one instance at startup and inject it. |

## Structural: how objects are composed

Four of these are wrappers. Tell them apart by what the client sees and why the wrapper exists.

| Pattern | Client sees | Intent | Example |
|---|---|---|---|
| **Adapter** | The interface our code expects | Convert an interface we do not control | Wrap a third-party payment SDK behind our `PaymentProvider` |
| **Facade** | One simpler entry point | Hide a multi-step subsystem | `checkout()` calls payment, inventory and shipping |
| **Decorator** | The same interface as the wrapped object | Add behavior, stackable | Logging, retry or caching around a client, in any combination |
| **Proxy** | The same interface as the wrapped object | Control access or timing | Permission check, lazy loading, remote stub |
| **Composite** | One interface for a single item and a group | Treat a tree uniformly | A product and a bundle of products both answer `price()` |

Decorator and Proxy have the same shape. If the wrapper adds something the caller wanted, it is a Decorator; if
it decides whether or when the real object is reached, it is a Proxy. A Decorator that changes the interface is
not a Decorator.

One object can play two roles depending on who is looking. A class that implements our `PaymentProvider` and
calls a vendor SDK inside is an Adapter toward the SDK and a Strategy toward `Checkout`. Name both when both
matter, and say which decision each one carries.

## Behavioral: who decides what happens

| Pattern | Use when | Tell it apart |
|---|---|---|
| **Strategy** | The caller or configuration swaps an algorithm: this month's discount policy | The behavior is chosen from outside and does not change itself. |
| **State** | The same request gets a different response as the object moves through stages: paid, shipped, refunded | The object's own state selects the behavior, and states decide the next state. Make forbidden transitions impossible to express. |
| **Observer** | Others must be told when something changes: order status to screens and notification services | Subscribers register and are notified. Unsubscribe when the subscriber goes away, or it leaks and fires into nothing. |
| **Visitor** | The set of types is stable and operations keep being added: tax, reports, export over the same product types | Adding an operation is one new visitor. Adding a type means editing every visitor. Wrong tool when types change often. |

Strategy and State share a class diagram. Ask who replaces the behavior: someone outside (Strategy) or the
object as it progresses (State).

## Selection by symptom

| Symptom | Start with |
|---|---|
| Same `switch` on a type in several files | One interface + Simple Factory; Strategy if the behavior is the thing that varies |
| Constructor with many optional or boolean arguments | Named-argument object first; Builder if assembly has steps or validation |
| Tests need the network, the clock or a real SDK | Dependency injection; Adapter over the SDK |
| A third-party API shape leaks through the codebase | Adapter |
| Callers repeat the same five calls in the same order | Facade (or just a function) |
| Cross-cutting behavior copied into each implementation | Decorator |
| `if (status === …)` chains scattered across methods | State |
| A module calls three others directly to tell them something happened | Observer, if the list of listeners actually grows |
| Items and groups of items handled by separate, parallel code | Composite |

## Red flags in a diff

Each of these is a finding under "unearned structure" unless the three questions justify it.

- An interface or abstract class with exactly one implementation, and no test double using it
- A factory that always returns the same class
- An Abstract Factory where only one family exists
- A Builder for an object with two or three fields
- A Singleton reached from inside business logic instead of passed in
- Observers that trigger each other in a chain, or a subscription with no unsubscribe
- A Strategy whose variants are all selected by a `switch` the caller still has to write
- A Visitor over a type set that is still growing
- Generic names with no domain meaning: `Manager`, `Handler`, `Processor`, `BaseAbstract…`
- Configuration, plugin loading or a registry added for variants that do not exist
- The pattern's name in a class or commit message, with a structure that does not match it

Agent-written code leans toward these because adding structure looks thorough. Removing it is a valid outcome.

## When to keep the `switch`

Keep a plain conditional when all of these hold: the variants are few and listed in one place, each branch is
short, the set changes rarely, and the compiler or a test catches a missing case. Move to Strategy when branches
grow their own state or dependencies, when the same condition appears in a second place, or when variants need
to be tested and deployed independently.

## Prompt phrasing

| Vague | Pinned |
|---|---|
| "Make payments easier to extend" | "Replace the payment `switch` with Strategy: `PaymentProvider` interface, one class per provider, selection only in `createProvider`" |
| "Clean up the API client" | "Put an Adapter over the vendor SDK so nothing outside `clients/` imports it; keep method names from our interface" |
| "Add logging and retry" | "Add logging and retry as Decorators around `HttpClient`, same interface, composable in either order" |
| "Handle order statuses properly" | "Model order status as State; list the allowed transitions; an illegal transition is a type error or throws" |

Always add what must stay the same and what must not be added.
