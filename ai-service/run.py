"""Run the AI service."""

import os
import uvicorn

if __name__ == "__main__":
    dev_mode = os.getenv("DEV_MODE", "false").lower() == "true"
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=int(os.getenv("AI_SERVICE_PORT", "8001")),
        reload=dev_mode,
        log_level="info",
    )
