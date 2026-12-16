package com.scalesec.vulnado;

import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LoginController {
  @PostMapping(value = "/login", produces = MediaType.APPLICATION_JSON_VALUE,
      consumes = MediaType.APPLICATION_JSON_VALUE)
  LoginResponse login(@RequestBody LoginRequest input) {
    return new LoginResponse(User.authenticate(input.username, input.password), input.username);
  }
}

class LoginRequest {
  public String username;
  public String password;
}

class LoginResponse {
  public final String token;
  public final String username;

  LoginResponse(String token, String username) {
    this.token = token;
    this.username = username;
  }
}

@ResponseStatus(HttpStatus.UNAUTHORIZED)
class Unauthorized extends RuntimeException {
  Unauthorized() {
    super("Access denied");
  }
}
