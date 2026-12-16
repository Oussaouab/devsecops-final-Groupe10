package com.scalesec.vulnado;

import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class CowController {
  @GetMapping(value = "/cowsay", produces = MediaType.TEXT_PLAIN_VALUE)
  String cowsay(@RequestParam(defaultValue = "I love Linux!") String input) {
    return Cowsay.run(input);
  }
}
