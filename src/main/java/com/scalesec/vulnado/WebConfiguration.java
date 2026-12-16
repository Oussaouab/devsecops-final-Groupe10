package com.scalesec.vulnado;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.CorsRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfiguration implements WebMvcConfigurer {
  private static final String[] CLIENT_ORIGINS = {"http://localhost:1337", "http://127.0.0.1:1337"};

  @Override
  public void addCorsMappings(CorsRegistry registry) {
    registry.addMapping("/login").allowedOrigins(CLIENT_ORIGINS)
        .allowedMethods("POST").allowedHeaders("Content-Type");
    registry.addMapping("/comments").allowedOrigins(CLIENT_ORIGINS)
        .allowedMethods("GET", "POST").allowedHeaders("Content-Type", "x-auth-token");
    registry.addMapping("/comments/*").allowedOrigins(CLIENT_ORIGINS)
        .allowedMethods("DELETE").allowedHeaders("x-auth-token");
  }
}
