# Quiz: Open WebUI

**Module:** Local AI
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Explain the roles of Open WebUI, a model backend, a browser, and persistent application data

## Questions

1. 1. Does Open WebUI normally perform model inference itself, or does it send requests to a model backend?
2. 2. Why can OLLAMA_BASE_URL=http://127.0.0.1:11434 fail when Open WebUI runs in a container?
3. 3. What is the security effect of publishing 127.0.0.1:3000:8080 instead of 0.0.0.0:3000:8080?
4. 4. Why should /app/backend/data be stored persistently?
5. 5. Why should WEBUI_SECRET_KEY remain stable and confidential?
6. 6. What does ENABLE_SIGNUP=false accomplish?
7. 7. Why is a floating container image tag undesirable for production?
8. 8. What additional control is normally required to provide secure browser access from other machines while retaining a loopback application listener?
9. 9. Why does a successful browser page load not prove that the model backend is working?
10. 10. Why does this lab avoid starting the Compose service?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
