const area = document.querySelector('#application-area');
const count = document.querySelector('#application-count');
const groups = document.querySelectorAll('.application-group');

area.addEventListener('change', () => {
  let total = 0;
  for (const group of groups) {
    let groupCount = 0;
    for (const card of group.querySelectorAll('.application-card')) {
      const visible = area.value === 'all' || area.value === card.dataset.area;
      card.hidden = !visible;
      if (visible) groupCount++;
    }
    group.hidden = groupCount === 0;
    document.querySelector(`.application-jumps a[href="#${group.id}"]`).hidden = group.hidden;
    total += groupCount;
  }
  count.textContent = `${total} ${total === 1 ? 'role' : 'roles'} shown`;
});
