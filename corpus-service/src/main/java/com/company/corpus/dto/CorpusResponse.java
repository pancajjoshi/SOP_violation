package com.company.corpus.dto;

import io.swagger.v3.oas.annotations.media.Schema;

import java.time.LocalDateTime;

@Schema(description = "Response object for corpus data source operations")
public class CorpusResponse {
    
    @Schema(description = "Unique identifier of the corpus", example = "123")
    private Long id;
    
    @Schema(description = "Name of the corpus data source", example = "Financial Regulations 2023")
    private String name;
    
    @Schema(description = "Description of the corpus data source", example = "Latest financial compliance regulations")
    private String description;
    
    @Schema(description = "Secure endpoint URL for the corpus data source", example = "https://api.example.com/financial-data")
    private String endpointUrl;
    
    @Schema(description = "Whether the corpus source is active", example = "true")
    private Boolean active;
    
    @Schema(description = "Timestamp when the corpus was created", example = "2023-01-01T10:00:00Z")
    private LocalDateTime createdAt;
    
    @Schema(description = "Timestamp when the corpus was last updated", example = "2023-01-02T15:30:00Z")
    private LocalDateTime updatedAt;

    // Getters and setters
    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public String getDescription() {
        return description;
    }

    public void setDescription(String description) {
        this.description = description;
    }

    public String getEndpointUrl() {
        return endpointUrl;
    }

    public void setEndpointUrl(String endpointUrl) {
        this.endpointUrl = endpointUrl;
    }

    public Boolean getActive() {
        return active;
    }

    public void setActive(Boolean active) {
        this.active = active;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }

    public void setUpdatedAt(LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }
}
