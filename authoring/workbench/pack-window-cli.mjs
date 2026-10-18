#!/usr/bin/env node
import {packWindow} from './packed-runtime.mjs';

let input='';
for await(const chunk of process.stdin)input+=chunk;
let values;
try{values=JSON.parse(input);}
catch(error){throw Error('Expected one JSON object on stdin.',{cause:error});}
if(!values||typeof values!=='object'||Array.isArray(values))throw Error('Expected one JSON object on stdin.');
process.stdout.write(packWindow(values));
