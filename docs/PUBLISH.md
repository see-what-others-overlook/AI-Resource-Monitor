# Publication checklist

1. Run the program on your own Mac; confirm actual sensors, no unintended system changes, and compare with Activity Monitor. Optional macmon may be needed. Export and review a sanitized report.
2. Review all source files and confirm MIT licensing and copyright holder. This distribution is independently written; no SWAP_VIDEO or N1 source was imported.
3. Create a public GitHub repository named AI-Resource-Monitor, preferably empty if using git push. For a repository already initialized on GitHub, clone it and copy the reviewed source into that clone instead of force-pushing.
4. Commit the reviewed files, including LICENSE, README and tests. Do not commit logs, tokens, unrelated projects or private data. Never force-push over existing work.
5. After physical validation, create a release/tag v0.1.0, or label it as a pre-release if hardware checks remain incomplete. Link this product from the lab README. Do not claim autonomous resource protection or real hardware results before testing.
