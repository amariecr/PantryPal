
document.addEventListener(
    "DOMContentLoaded",
    function () {

        console.log(
            "PantryPal loaded successfully."
        );

        const deleteForms =
            document.querySelectorAll(".delete-form");

        deleteForms.forEach(function (form) {

            form.addEventListener(
                "submit",
                function (event) {

                    const itemName =
                        form.dataset.item || "this item";

                    const confirmed = window.confirm(
                        "Are you sure you want to delete "
                        + itemName + "?"
                    );

                    if (!confirmed) {

                        event.preventDefault();

                    }

                }
            );

        });

    }
);
