package com.scalesec.vulnado;

import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotEquals;
import static org.junit.Assert.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.options;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.junit4.SpringRunner;
import org.springframework.test.web.servlet.MockMvc;

@RunWith(SpringRunner.class)
@SpringBootTest
@AutoConfigureMockMvc
public class VulnadoApplicationTests {
  @Autowired
  private MockMvc mvc;

  @Test
  public void contextLoads() {}

  @Test
  public void passwordsAreSaltedAndLegacyValuesAreRejected() {
    String password = "workshop test passphrase";
    String hash = PasswordHash.create(password);
    assertNotEquals(hash, PasswordHash.create(password));
    assertTrue(PasswordHash.matches(password, hash));
    assertFalse(PasswordHash.matches("different password", hash));
    assertFalse(PasswordHash.matches(password, "disabled"));
  }

  @Test
  public void commentsRequireAuthenticationForReadsAndWrites() throws Exception {
    mvc.perform(get("/comments")).andExpect(status().isUnauthorized());
    mvc.perform(post("/comments").contentType("application/json").content("{\"body\":\"Workshop comment\"}"))
        .andExpect(status().isUnauthorized());
    mvc.perform(delete("/comments/demo")).andExpect(status().isUnauthorized());
  }

  @Test
  public void corsAcceptsOnlyTheLocalClient() throws Exception {
    mvc.perform(options("/login").header("Origin", "http://localhost:1337")
        .header("Access-Control-Request-Method", "POST")
        .header("Access-Control-Request-Headers", "Content-Type"))
        .andExpect(status().isOk())
        .andExpect(header().string("Access-Control-Allow-Origin", "http://localhost:1337"));
    mvc.perform(options("/login").header("Origin", "https://example.test")
        .header("Access-Control-Request-Method", "POST"))
        .andExpect(status().isForbidden())
        .andExpect(header().doesNotExist("Access-Control-Allow-Origin"));
  }

  @Test
  public void linksRejectUnapprovedDestinationsAndMethods() throws Exception {
    for (String path : new String[]{"/links", "/links-v2"}) {
      mvc.perform(get(path).param("url", "https://example.test/")).andExpect(status().isBadRequest());
      mvc.perform(post(path).param("url", "http://internal_site/")).andExpect(status().isMethodNotAllowed());
    }
  }

  @Test
  public void cowUsesPlainTextWithoutAnExternalProcess() throws Exception {
    mvc.perform(get("/cowsay").param("input", "Workshop"))
        .andExpect(status().isOk())
        .andExpect(content().contentTypeCompatibleWith("text/plain"))
        .andExpect(content().string(org.hamcrest.Matchers.containsString("Workshop")));
    mvc.perform(post("/cowsay")).andExpect(status().isMethodNotAllowed());
  }
}
