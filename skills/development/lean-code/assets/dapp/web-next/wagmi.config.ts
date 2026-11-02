import { defineConfig } from '@wagmi/cli'
import { foundry, react } from '@wagmi/cli/plugins'

// `pnpm generate`: builds ../contracts with forge and writes typed ABIs + hooks.
export default defineConfig({
  out: 'src/generated.ts',
  plugins: [foundry({ project: '../contracts' }), react()],
})
