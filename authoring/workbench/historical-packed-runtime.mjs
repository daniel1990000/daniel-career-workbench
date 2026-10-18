import {isDeepStrictEqual} from 'node:util';
import {unpackWindow} from './packed-runtime.mjs';

export function readLegacyWindowValue(script,windowKey){
  if(typeof script!=='string'||typeof windowKey!=='string'||!windowKey)throw Error('Invalid legacy runtime input.');
  const prefix=`window.${windowKey} = `,suffix=';\n';
  if(!script.startsWith(prefix)||!script.endsWith(suffix))throw Error('Unexpected legacy runtime format.');
  let value;
  try{value=JSON.parse(script.slice(prefix.length,-suffix.length));}
  catch(error){throw Error('Invalid legacy runtime payload.',{cause:error});}
  return value;
}

export function verifyCanonicalPackedReplacement(packedScript,legacyScript,windowKey){
  const values=unpackWindow(packedScript);
  if(!isDeepStrictEqual(Object.keys(values),[windowKey]))throw Error('Packed runtime exposes unexpected window keys.');
  const baseline=readLegacyWindowValue(legacyScript,windowKey);
  if(!isDeepStrictEqual(values[windowKey],baseline))throw Error('Packed runtime does not match the protected legacy baseline.');
  return values[windowKey];
}
