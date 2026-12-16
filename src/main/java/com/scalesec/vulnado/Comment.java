package com.scalesec.vulnado;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

public class Comment {
  public final String id;
  public final String username;
  public final String body;
  public final Timestamp created_on;

  private Comment(String id, String username, String body, Timestamp createdOn) {
    this.id = id;
    this.username = username;
    this.body = body;
    this.created_on = createdOn;
  }

  static Comment create(String username, String body) {
    if (body == null || body.trim().isEmpty() || body.length() > 500) {
      throw new BadRequest("Enter a comment between 1 and 500 characters");
    }
    Comment comment = new Comment(UUID.randomUUID().toString(), username, body, Timestamp.from(Instant.now()));
    try (Connection connection = Postgres.connection();
         PreparedStatement query = connection.prepareStatement(
             "INSERT INTO comments (id, username, body, created_on) VALUES (?, ?, ?, ?)")) {
      query.setString(1, comment.id);
      query.setString(2, comment.username);
      query.setString(3, comment.body);
      query.setTimestamp(4, comment.created_on);
      query.executeUpdate();
      return comment;
    } catch (SQLException e) {
      throw new ServerError("Unable to save the comment");
    }
  }

  static List<Comment> fetchAll() {
    List<Comment> comments = new ArrayList<>();
    try (Connection connection = Postgres.connection();
         PreparedStatement query = connection.prepareStatement(
             "SELECT id, username, body, created_on FROM comments ORDER BY created_on, id");
         ResultSet rows = query.executeQuery()) {
      while (rows.next()) {
        comments.add(new Comment(rows.getString("id"), rows.getString("username"),
            rows.getString("body"), rows.getTimestamp("created_on")));
      }
      return comments;
    } catch (SQLException e) {
      throw new ServerError("Unable to read comments");
    }
  }

  static boolean delete(String id, String username) {
    try (Connection connection = Postgres.connection();
         PreparedStatement query = connection.prepareStatement("DELETE FROM comments WHERE id = ? AND username = ?")) {
      query.setString(1, id);
      query.setString(2, username);
      return query.executeUpdate() == 1;
    } catch (SQLException e) {
      throw new ServerError("Unable to delete the comment");
    }
  }
}
