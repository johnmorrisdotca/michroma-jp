# Agents: Michroma JP (working name)

- **Ports.** Only 9027 to 9051 (this project's block): 9027 demo and dev server, 9028 browser tests, 9029 pictures, 9030 and up for anything else and for worktrees. Every server and Playwright run names its port explicitly.
- **Licence.** SIL Open Font License 1.1. Michroma's copyright line stays first in every notice. The kana are our own drawings, built from Michroma's own geometry: other Japanese fonts may be shown beside ours on review sheets, but no outline, point or measurement is taken from them.
- **No kana is done until a person has looked at the review sheet.** Passing tests is not the bar.
- **Commits carry a person's name, never a tool's.** No co-author trailer naming a model or tool, and no tool or model name in a commit, pull request, code, comment or doc.
- **Gate.** Run `pnpm check` for Biome, strict TypeScript, the build, the font tests, Vitest coverage, and the package dry run. Vitest coverage floors may only rise. Run `pnpm test:browser` for the Playwright screenshots and axe checks. The lane uses 9030 for its demo and 9031 for its browser tests.
- **Generated assets.** Run `pnpm fonts` for the font files, CSS entry, and character metadata. Run `pnpm pictures` for the comparison sheets and the built demo and review pages.
