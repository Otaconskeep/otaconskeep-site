# Quiz: NVIDIA Container Toolkit and GPU Containers

**Module:** Local AI
**Activity type:** Quiz / retrieval practice
**Target:** ≥80%
**Objective:** Describe the separation between the host NVIDIA kernel driver, NVIDIA Container Toolkit, OCI runtime integration, CDI specifications, and the container image

## Questions

1. Where does the NVIDIA kernel driver used by a GPU container run?
2. Why does seeing nvidia-smi inside a container not prove that the image contains nvidia-smi or an NVIDIA kernel driver?
3. What role does NVIDIA Container Toolkit play between a container request and the host GPU?
4. What is CDI, and how does it differ conceptually from selecting a named NVIDIA runtime?
5. Why is the existence of compose-rendered.yaml insufficient evidence that docker compose config succeeded?
6. What two conditions does this lesson require before declaring the Compose rendering validated?
7. Why should a production GPU image use a repository digest rather than only a tag?
8. Does a successful docker compose config operation prove that CUDA will work on the host?
9. What should be checked first when a GPU container cannot communicate with the NVIDIA driver?
10. Why is unrestricted access to the Docker daemon a security concern?

## After scoring

- Missed items → return to Reading → redo Feynman Retry → reattempt.

<!-- answer key is maintained in instructor materials / automation batch report; not printed for students -->
