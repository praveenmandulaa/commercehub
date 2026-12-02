import {test} from 'node:test';import assert from 'node:assert/strict';import {enterpriseTabs} from './enterprise-policy.mjs';
test('customer has no enterprise tabs',()=>assert.deepEqual(enterpriseTabs({enterprise:false}),[]));
test('manager sees only permitted tabs',()=>assert.deepEqual(enterpriseTabs({enterprise:true,manage_users:false}),['Overview','Permissions']));
test('administrator sees management tabs',()=>assert.deepEqual(enterpriseTabs({enterprise:true,manage_users:true}),['Overview','Permissions','Users','Audit']));
