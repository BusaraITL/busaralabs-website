const toggle = document.querySelector('#menu');
const navigation = document.querySelector('#primary');
const narrow = matchMedia('(max-width: 850px)');

function displayMenu(open) {
  toggle.hidden = !narrow.matches;
  toggle.setAttribute('aria-expanded', String(open));
  navigation.hidden = narrow.matches && !open;
  toggle.textContent = open ? 'Close' : 'Menu';
}
toggle.addEventListener('click', () => displayMenu(navigation.hidden));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && narrow.matches && !navigation.hidden) {
    displayMenu(false);
    toggle.focus();
  }
});
narrow.addEventListener('change', () => displayMenu(false));
displayMenu(false);
