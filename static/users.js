// static/users.js
document.addEventListener('DOMContentLoaded', () => {
  const modal = document.getElementById('userModal');
  const modalTitle = document.getElementById('modalTitle');
  const modalClose = document.getElementById('modalClose');
  const modalCancel = document.getElementById('modalCancel');
  const userForm = document.getElementById('userForm');
  const formUserId = document.getElementById('formUserId');
  const formUsername = document.getElementById('formUsername');
  const formPassword = document.getElementById('formPassword');
  const modalSubmit = document.getElementById('modalSubmit');
  const togglePwd = document.getElementById('togglePwd');

  const btnNew = document.getElementById('btnNewUser');
  const editButtons = document.querySelectorAll('.btn-edit');
  const searchInput = document.getElementById('userSearch');
  const tableRows = document.querySelectorAll('.users-table tbody tr[data-userid]');

  function openModal(mode='create', data={}) {
    modal.setAttribute('aria-hidden', 'false');
    document.body.style.overflow = 'hidden';
    if (mode === 'create') {
      modalTitle.textContent = 'Create user';
      // prefer form data-create-action if provided
      const createAction = userForm.getAttribute('data-create-action') || '/users/create';
      userForm.action = createAction;
      formUserId.value = '';
      formUsername.value = '';
      formPassword.value = '';
      modalSubmit.textContent = 'Create';
      formUsername.focus();
    } else if (mode === 'edit') {
      modalTitle.textContent = 'Edit user';
      // set action to edit endpoint
      userForm.action = `/users/edit/${data.id}`;
      formUserId.value = data.id;
      formUsername.value = data.username || '';
      formPassword.value = '';
      modalSubmit.textContent = 'Save';
      formUsername.focus();
    }
  }

  function closeModal() {
    modal.setAttribute('aria-hidden', 'true');
    document.body.style.overflow = '';
  }

  // open create modal
  if (btnNew) {
    btnNew.addEventListener('click', () => openModal('create'));
  }

  // open edit modal for each edit button (support dynamically added rows)
  function attachEditHandlers() {
    document.querySelectorAll('.btn-edit').forEach(btn => {
      if (btn._enhanced) return;
      btn._enhanced = true;
      btn.addEventListener('click', (e) => {
        const id = btn.getAttribute('data-id');
        const username = btn.getAttribute('data-username');
        openModal('edit', { id, username });
      });
    });
  }
  attachEditHandlers();

  modalClose.addEventListener('click', closeModal);
  modalCancel.addEventListener('click', closeModal);

  // close modal when clicking outside dialog
  modal.addEventListener('click', (e) => {
    if (e.target === modal) closeModal();
  });

  // close on Escape
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && modal.getAttribute('aria-hidden') === 'false') closeModal();
  });

  // toggle password visibility
  if (togglePwd) {
    togglePwd.addEventListener('click', () => {
      const shown = togglePwd.getAttribute('aria-pressed') === 'true';
      togglePwd.setAttribute('aria-pressed', String(!shown));
      if (shown) {
        formPassword.setAttribute('type', 'password');
        togglePwd.textContent = 'Show';
      } else {
        formPassword.setAttribute('type', 'text');
        togglePwd.textContent = 'Hide';
      }
      formPassword.focus();
    });
  }

  // Simple client validation on submit:
  userForm.addEventListener('submit', (e) => {
    const action = userForm.action || '';
    // When creating, password must be present
    if (action.endsWith('/create')) {
      if (!formUsername.value.trim() || !formPassword.value) {
        e.preventDefault();
        alert('Please provide a username and password.');
      }
    }
    // When editing, username required (password optional)
    if (action.includes('/users/edit/')) {
      if (!formUsername.value.trim()) {
        e.preventDefault();
        alert('Username cannot be empty.');
      }
    }
  });

  // Live client-side search
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      const q = searchInput.value.trim().toLowerCase();
      tableRows.forEach(row => {
        const id = row.getAttribute('data-userid') || '';
        const username = row.getAttribute('data-username') || '';
        const matches = q === '' || id.toLowerCase().includes(q) || username.toLowerCase().includes(q);
        row.style.display = matches ? '' : 'none';
      });
    });
  }

});
