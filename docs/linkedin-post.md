I built **OnboardFlow**, a generic customer onboarding automation project using n8n and Google Chat.

The goal was to model the full operational workflow—not only the successful path.

A user can start an onboarding request from Google Chat. The workflow then:

→ Parses and validates the request  
→ Checks whether approval is required  
→ Creates a customer workspace  
→ Activates the selected services  
→ Configures the required resources  
→ Creates the initial user  
→ Tracks each step independently  
→ Classifies failures and prepares safe retry behavior  
→ Records audit events  
→ Sends a clear completion response  

I deliberately kept the execution path deterministic. Automated setup actions should follow explicit rules, validated inputs, approved permissions, and traceable API calls.

The most interesting engineering challenge was partial failure.

When several systems are involved, it is not enough to know that “the workflow failed.” The system should also know:

• Which steps already completed  
• Which operation can be retried safely  
• Whether a duplicate request already exists  
• Who started or approved the request  
• When manual action is required  

To address that, the project includes:

• Idempotency-based duplicate prevention  
• Step-level status tracking  
• Reusable n8n sub-workflows  
• Approval callbacks  
• Retry classification and backoff metadata  
• A status and audit store  
• A FastAPI mock service  
• Docker-based local setup  
• Sanitized workflow exports and sample payloads  

The repository also contains separate architecture and workflow images that can be reused as a project carousel.

Tech: n8n, Google Chat, FastAPI, SQLite, Docker, JavaScript, Python, REST APIs.

#n8n #GoogleChat #WorkflowAutomation #PlatformEngineering #SystemDesign #APIs #DeveloperTools #Automation #SoftwareEngineering
