import 'fake-indexeddb/auto'
import { IDBFactory } from 'fake-indexeddb'
import { progressStoreContract } from './contract'
import { MemoryStore, openDeviceStore } from './store'

progressStoreContract('MemoryStore', async () => new MemoryStore())
progressStoreContract('Device store (IndexedDB)', async () => {
  globalThis.indexedDB = new IDBFactory() // a fresh, empty database per test
  return openDeviceStore()
})
