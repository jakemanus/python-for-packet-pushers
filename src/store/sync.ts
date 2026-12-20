// Syncing is a union of two event logs: every event has a permanent id, so nothing ever conflicts.
// The same step merges a guest's progress into their account on sign-in and catches up after offline use.
import type { ProgressEvent } from '../engine/engine'
import type { ProgressStore } from './store'

type Batchable = ProgressStore & { appendMany?(events: ProgressEvent[]): Promise<void> }

export async function syncLogs(device: ProgressStore, account: Batchable) {
  const [mine, theirs] = await Promise.all([device.all(), account.all()])
  const onAccount = new Set(theirs.map((e) => e.id))
  const onDevice = new Set(mine.map((e) => e.id))
  const up = mine.filter((e) => !onAccount.has(e.id))
  const down = theirs.filter((e) => !onDevice.has(e.id))
  if (up.length) {
    if (account.appendMany) await account.appendMany(up)
    else for (const e of up) await account.append(e)
  }
  for (const e of down) await device.append(e)
  return { uploaded: up.length, downloaded: down.length }
}
