# Notes

### Overal Architecture/Pattern
I refactored the application from a single file code into a modular architecture. Here are some details of my code:

- **App/Services**: Handles low-level infrastructure (Qdrant, Embeddings). I encapsulated the "fallback" logic entirely within `StorageService`. This ensures the upper layers (API/Workflow) remain agnostic to whether the data is stored in memory or a vector database.
- **App/Tools**: Contains Retrieval and Answering functionality into a separated tool. By separating `RetrievalTools` and `AnswerTools` from the graph definition itself, it makes the graph code more focus and easier to maintain and scale.
- **App/Workflow (Controller)**: The `WorkflowController` is responsible solely for graph orchestrator. It acts as the "brain" that will delegate the each task to the tool that is responsible.
- **App/API**: Purely handles HTTP request validation and response formatting, keeping the business logic completely for getting mixed up when maintaining the code.

### Explicit Dependencies & Injection
Instead of relying on global variables scattered around the code, I set up the services to be instantiated just once (Singleton style) and passed them directly into the `WorkflowController` and its tools. This makes the system much easier to test—for example, we can easily mock the `StorageService` during unit tests so we don't need a real Qdrant instance running just to check if the logic works. But I am fully aware that this is something that is new to me and there are still many things I should learn about.

### Trade-off: Internal Logic vs. Abstract Interface
I initially considered going full "Strategy Pattern" for the storage—creating an abstract interface with separate classes for `QdrantStorage` and `MemoryStorage`. 
*   **Decision**: I decided to keep it simple with a single `StorageService` class that handles the fallback logic internally.
*   **Reasoning**: For a demo of this size, creating multiple class files a bit too much and will make the complexity on readability and maintainability higher. At the end my current approach is still capable to keep the file structure simple but realiable to do document searching and retrieving.

### Improvements to Maintainability
*   **Configuration Safety**: I use `pydantic-settings` to handle environment variables, ensuring the app raises a fails if configuration is invalid at runtime.
*   **Separation of Concerns**: The LangGraph definition is now readable as a configuration of flows, rather than being mixed up with retrieval logic. If we want to add a new step, we only will only need to define a new Tool and adding one line to the Controller, without changing the existing code too much.