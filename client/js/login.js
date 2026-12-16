"use strict";

const loginForm = document.getElementById("login-form");
const loginStatus = document.getElementById("login-status");

loginForm.addEventListener("submit", async function (event) {
  event.preventDefault();
  const username = document.getElementById("inputUsername").value;
  const password = document.getElementById("inputPassword").value;

  try {
    const response = await fetch("http://localhost:8080/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({username, password})
    });
    if (!response.ok) {
      loginStatus.textContent = "Sign-in failed. Check your username and password.";
      return;
    }
    const session = await response.json();
    sessionStorage.setItem("jwt", session.token);
    sessionStorage.setItem("username", session.username);
    window.location.replace("index.html");
  } catch (error) {
    loginStatus.textContent = "The API is unavailable. Try again.";
  }
});
