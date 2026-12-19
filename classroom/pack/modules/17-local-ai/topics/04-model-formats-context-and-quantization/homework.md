# Homework: Model Formats, Context, and Quantization

**Module:** Local AI
**Activity type:** Homework / independent application
**Objective:** Distinguish a model architecture from a model serialization or deployment format.

## Requirements

### tasks
Extend the synthetic manifest with a second hypothetical architecture that has the same layer count and head dimension but only one KV head. Calculate how its cache estimate differs without claiming a quality or speed result.
Add a context-budget function that accepts configured context, system tokens, history tokens, retrieved-document tokens, user tokens, and reserved generation tokens. Make it report whether the request fits.
Create a model-selection checklist covering architecture, tokenizer, chat template, license, provenance, hash, format version, quantization type, context requirement, RAM, VRAM, and runtime support.
Choose one inference runtime used in your homelab and document the model formats and quantization families supported by the exact installed version. Cite only its official documentation or release notes.
Explain in 200 to 300 words why an advertised maximum context value should not be interpreted as a guarantee of unchanged output quality at that length.

### submission
Submit the revised files under /opt/lab-classroom/class95/, the completed compatibility checklist, and a short explanation separating calculated estimates from measured observations.

## Submit / record

- [ ] Evidence artifacts (secrets redacted)
- [ ] Spiral connections written
- [ ] Ready for topic quiz
