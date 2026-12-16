package com.scalesec.vulnado;

import io.jsonwebtoken.JwtException;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.SignatureAlgorithm;
import io.jsonwebtoken.security.Keys;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.util.Date;
import javax.crypto.SecretKey;

public class User {
  private static final SecretKey SESSION_KEY = Keys.secretKeyFor(SignatureAlgorithm.HS256);
  private final String username;
  private final String passwordHash;

  private User(String username, String passwordHash) {
    this.username = username;
    this.passwordHash = passwordHash;
  }

  static String authenticate(String username, String password) {
    if (username == null || username.isEmpty() || username.length() > 50) {
      throw new Unauthorized();
    }
    User user = fetch(username);
    if (!PasswordHash.matches(password, user == null ? null : user.passwordHash)) {
      throw new Unauthorized();
    }
    Instant now = Instant.now();
    return Jwts.builder().setSubject(user.username).setIssuedAt(Date.from(now))
        .setExpiration(Date.from(now.plusSeconds(3600))).signWith(SESSION_KEY).compact();
  }

  static String authenticatedUsername(String token) {
    if (token == null || token.isEmpty() || token.length() > 2048) {
      throw new Unauthorized();
    }
    try {
      return Jwts.parser().setSigningKey(SESSION_KEY).parseClaimsJws(token).getBody().getSubject();
    } catch (JwtException | IllegalArgumentException e) {
      throw new Unauthorized();
    }
  }

  private static User fetch(String username) {
    try (Connection connection = Postgres.connection();
         PreparedStatement query = connection.prepareStatement("SELECT username, password FROM users WHERE username = ?")) {
      query.setString(1, username);
      try (ResultSet rows = query.executeQuery()) {
        return rows.next() ? new User(rows.getString("username"), rows.getString("password")) : null;
      }
    } catch (SQLException e) {
      throw new ServerError("Unable to read users");
    }
  }
}
