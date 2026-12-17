// Trip reminders: honest card, calendar file with Cairo times and 30-minute alarms, needs an arrival date.
import { describe, expect, test } from 'vitest';
import { boot, settle } from './boot';

describe('trip reminders', () => {
  test('without an arrival date the calendar button is disabled and the card says why', async () => {
    const a = await boot({ lang: 'en', profile: { name: 'T', arrive: '', days: 3, interests: [] } });
    a.api.go('trip', {}); await settle();
    const h = a.html();
    expect(h).toContain(a.api.t('rem9NoDate'));
    expect(h).toMatch(/data-act="x9Ics" disabled/);
    expect(h).toContain(a.api.t('rem9D'));
  });
  test('the calendar file uses Cairo time, one event per timed stop, 30-minute alarms', async () => {
    const a = await boot({ lang: 'en', profile: { name: 'T', arrive: '2027-01-10', days: 2, interests: [] },
      itin: [[{ id: 'pyramids', time: '09:00' }, { id: 'karnak', time: 'x' }], [{ id: 'karnak', time: '14:30' }]] });
    const ics: string = a.m.tripIcs9();
    expect(ics).toContain('BEGIN:VCALENDAR');
    expect((ics.match(/BEGIN:VEVENT/g) || []).length).toBe(2);
    expect(ics).toContain('DTSTART:20270110T070000Z'); // 09:00 Cairo in January = 07:00 UTC
    expect(ics).toContain('DTSTART:20270111T123000Z');
    expect(ics).toContain('TRIGGER:-PT30M');
  });
});
