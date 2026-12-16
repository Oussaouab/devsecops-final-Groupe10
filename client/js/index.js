"use strict";

const api = "http://localhost:8080";
const container = document.getElementById("comments-container");
const template = document.getElementById("comment-template");
const field = document.getElementById("new-comment");
const statusNode = document.getElementById("comment-status");
const token = sessionStorage.getItem("jwt");
const username = sessionStorage.getItem("username");

function signOut() {
  sessionStorage.removeItem("jwt");
  sessionStorage.removeItem("username");
  window.location.replace("login.html");
}

async function request(path, options = {}) {
  const headers = new Headers(options.headers);
  headers.set("x-auth-token", token);
  const response = await fetch(api + path, {...options, headers});
  if (response.status === 401) {
    signOut();
  }
  if (!response.ok) {
    throw new Error("Request failed");
  }
  return response;
}

function renderComment(comment) {
  const node = template.content.cloneNode(true);
  node.querySelector(".comment-author").textContent = comment.username;
  node.querySelector(".comment-date").textContent = comment.created_on;
  node.querySelector(".card-text").textContent = comment.body;
  const remove = node.querySelector(".delete-comment");
  remove.hidden = comment.username !== username;
  remove.addEventListener("click", async function () {
    try {
      await request("/comments/" + encodeURIComponent(comment.id), {method: "DELETE"});
      await refresh();
    } catch (error) {
      statusNode.textContent = "Unable to delete the comment.";
    }
  });
  return node;
}

async function refresh() {
  const response = await request("/comments");
  const comments = await response.json();
  container.replaceChildren(...comments.map(renderComment));
  statusNode.textContent = "";
}

document.getElementById("signout").addEventListener("click", signOut);
document.getElementById("submit-comment").addEventListener("click", async function () {
  if (!field.value.trim()) {
    statusNode.textContent = "Enter a comment.";
    return;
  }
  try {
    await request("/comments", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({body: field.value})
    });
    field.value = "";
    await refresh();
  } catch (error) {
    statusNode.textContent = "Unable to save the comment.";
  }
});

if (token) {
  refresh().catch(function () {
    statusNode.textContent = "Unable to read comments.";
  });
} else {
  signOut();
}
