document.addEventListener("DOMContentLoaded", function () {

    const button = document.getElementById("testButton");
    const message = document.getElementById("message");

    button.addEventListener("click", function () {
        message.textContent = "Success! JavaScript is working perfectly! 🎉";
        button.textContent = "Working!";
    });

});
