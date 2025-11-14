// testimonials.js - tab switcher
document.addEventListener('DOMContentLoaded', function() {
  const tabClient = document.getElementById('tab-client');
  const tabTeam = document.getElementById('tab-team');
  const panelClient = document.getElementById('panel-client');
  const panelTeam = document.getElementById('panel-team');

  function activate(tab) {
    if (tab === 'client') {
      tabClient.classList.add('active');
      tabTeam.classList.remove('active');
      panelClient.hidden = false;
      panelTeam.hidden = true;
      tabClient.setAttribute('aria-selected', 'true');
      tabTeam.setAttribute('aria-selected', 'false');
    } else {
      tabTeam.classList.add('active');
      tabClient.classList.remove('active');
      panelTeam.hidden = false;
      panelClient.hidden = true;
      tabTeam.setAttribute('aria-selected', 'true');
      tabClient.setAttribute('aria-selected', 'false');
    }
  }

  tabClient.addEventListener('click', () => activate('client'));
  tabTeam.addEventListener('click', () => activate('team'));

  // keyboard accessibility
  [tabClient, tabTeam].forEach((t) => {
    t.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
        e.preventDefault();
        if (t === tabClient) activate('team'); else activate('client');
      }
    });
  });
});
