import {search,describe,documentReview} from './client.mjs';
const matches=await search('invoice');
const description=await describe('document_extract');
const terms=await documentReview();
console.log(JSON.stringify({matches,description,terms}));
