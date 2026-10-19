import vinext from 'vinext';
import {defineConfig} from 'vite';
import {sites} from './build/sites-vite-plugin';
export default defineConfig(async()=>{
 const {cloudflare}=await import('@cloudflare/vite-plugin');
 process.env.CLOUDFLARE_CF_FETCH_ENABLED??='false';process.env.WRANGLER_SEND_METRICS??='false';
 return {plugins:[vinext(),sites(),cloudflare({viteEnvironment:{name:'rsc',childEnvironments:['ssr']},inspectorPort:false,config:{main:'./build/worker.ts',compatibility_date:'2026-10-04',compatibility_flags:['nodejs_compat'],assets:{binding:'ASSETS',run_worker_first:true},d1_databases:[{binding:'DB',database_name:'career-records',database_id:'00000000-0000-4000-8000-000000000000',migrations_dir:'./drizzle'}],r2_buckets:[{binding:'BUCKET',bucket_name:'career-documents'}]}})],build:{commonjsOptions:{include:[/node_modules/,/daniel-career-workbench\/dist\//]}},server:{fs:{allow:['..']}}};
});
