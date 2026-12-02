import {test} from 'node:test';import assert from 'node:assert/strict';import {errorText,hasSession} from './session.mjs';
test('requires both tokens',()=>{assert.equal(hasSession(null),false);assert.equal(hasSession({access:'a'}),false);assert.equal(hasSession({access:'a',refresh:'r'}),true)});
test('formats validation errors',()=>assert.equal(errorText({email:['Invalid']}),'email: Invalid'));
