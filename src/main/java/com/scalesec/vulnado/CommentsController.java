package com.scalesec.vulnado;

import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
public class CommentsController {
  @GetMapping(value = "/comments", produces = MediaType.APPLICATION_JSON_VALUE)
  List<Comment> comments(@RequestHeader(value = "x-auth-token", required = false) String token) {
    User.authenticatedUsername(token);
    return Comment.fetchAll();
  }

  @PostMapping(value = "/comments", produces = MediaType.APPLICATION_JSON_VALUE,
      consumes = MediaType.APPLICATION_JSON_VALUE)
  @ResponseStatus(HttpStatus.CREATED)
  Comment createComment(@RequestHeader(value = "x-auth-token", required = false) String token,
      @RequestBody CommentRequest input) {
    return Comment.create(User.authenticatedUsername(token), input.body);
  }

  @DeleteMapping("/comments/{id}")
  @ResponseStatus(HttpStatus.NO_CONTENT)
  void deleteComment(@RequestHeader(value = "x-auth-token", required = false) String token,
      @PathVariable String id) {
    if (!Comment.delete(id, User.authenticatedUsername(token))) {
      throw new ResponseStatusException(HttpStatus.NOT_FOUND);
    }
  }
}

class CommentRequest {
  public String body;
}

@ResponseStatus(HttpStatus.BAD_REQUEST)
class BadRequest extends RuntimeException {
  BadRequest(String message) {
    super(message);
  }
}

@ResponseStatus(HttpStatus.INTERNAL_SERVER_ERROR)
class ServerError extends RuntimeException {
  ServerError(String message) {
    super(message);
  }
}
