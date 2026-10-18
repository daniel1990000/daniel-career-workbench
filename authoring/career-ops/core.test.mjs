import test from 'node:test';
import assert from 'node:assert/strict';
import {discover, locationDecision} from './core.mjs';

const config = {title_filter: {positive: ['research']}};
const job = {
  company: 'Synthetic employer', title: 'Research Assistant',
  url: 'https://employer.example/jobs/123', location: 'Toronto, Canada'
};
const board = jobs => ({provider: 'synthetic', jobs});

test('an excluded occurrence cannot suppress a later usable capture of the same vacancy', () => {
  for (const excluded of [
    {...job, location: ''},
    {...job, location: 'Vancouver, Canada'},
    {...job, title: 'Unrelated role'}
  ]) {
    const result = discover([board([excluded]), board([job])], [], config);
    assert.equal(result.leads.length, 1, JSON.stringify(excluded));
    assert.equal(result.leads[0].location, job.location);
    assert.equal(result.decisions[1].decision, 'Needs full advert review');
    assert.notEqual(result.decisions[0].decision, 'Needs full advert review');
  }
});

test('discovery still deduplicates accepted aliases and preserves known dashboard identities', () => {
  const alias = {...job, url: job.url + '?utm_source=another-board'};
  const fresh = discover([board([job, alias])], [], config);
  assert.equal(fresh.leads.length, 1);
  assert.equal(fresh.decisions[1].decision, 'Duplicate in scan');
  const known = discover([board([job, alias])], [{...job, uid: 'retained-uid'}], config);
  assert.equal(known.leads.length, 0);
  assert(known.decisions.every(row => row.existing_uid === 'retained-uid'));
});

test('US towns named Toronto or Markham do not pass the GTA location gate', () => {
  for (const location of ['Toronto, OH, United States', 'Markham, IL, USA', 'Scarborough, ME, United States', 'Toronto, OH', 'Markham, IL']) {
    assert.equal(locationDecision(location), null, location);
    assert.equal(discover([board([{...job, location}])], [], config).leads.length, 0);
  }
  for (const location of ['Toronto, ON, Canada', 'Markham, Ontario', 'Remote, Canada', 'Toronto, Ontario; New York, United States']) {
    assert(locationDecision(location), location);
  }
});
