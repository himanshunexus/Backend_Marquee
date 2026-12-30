let deleteForms = document.querySelectorAll("[data-delete-form]");

for (let form of deleteForms) {
  form.addEventListener("submit", function (event) {
    let sure = confirm("Delete this file?");

    if (!sure) {
      event.preventDefault();
    }
  });
}
