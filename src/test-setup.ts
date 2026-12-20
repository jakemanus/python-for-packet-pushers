import '@testing-library/jest-dom/vitest'
import { cleanup } from '@testing-library/react'
import { afterEach, vi } from 'vitest'

// jsdom can't drive CodeMirror; component tests get a textarea with the same props (see editor/testing.tsx).
vi.mock('./editor/CodeEditor', () => import('./editor/testing'))

afterEach(() => cleanup())
