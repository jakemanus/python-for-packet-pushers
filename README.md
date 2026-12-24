# Python for Packet Pushers

Learn Python by parsing the output you already read every day: `show interfaces status`, BGP summaries, configs, eAPI JSON. A free, installable app for your phone and your PC, with XP, streaks and a skill map drawn as a network.

- Spec: [docs/SPEC.md](docs/SPEC.md) (issue #1)
- Glossary: [GLOSSARY.md](GLOSSARY.md)
- Decisions: [docs/adr/](docs/adr/)

## Develop

```bash
npm install
npm run dev        # http://localhost:5173
npm test           # unit tests
npm run test:e2e   # phone-sized end-to-end tests
npm run test:e2e:supabase   # the sign-in journey; needs `npx supabase start` and its env (see CI)
```

Merging to `main` deploys to GitHub Pages.
