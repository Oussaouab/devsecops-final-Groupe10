package com.scalesec.vulnado;

import java.io.IOException;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
public class LinksController {
  @GetMapping(value = {"/links", "/links-v2"}, produces = MediaType.APPLICATION_JSON_VALUE)
  List<String> links(@RequestParam String url) {
    try {
      return LinkLister.getLinks(url);
    } catch (IOException e) {
      throw new ResponseStatusException(HttpStatus.BAD_GATEWAY, "Directory unavailable");
    }
  }
}
