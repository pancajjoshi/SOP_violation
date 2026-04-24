package com.company.corpus.dto;

import io.swagger.v3.oas.annotations.media.Schema;

import javax.validation.constraints.NotBlank;
import javax.validation.constraints.NotNull;
import javax.validation.constraints.Pattern;

@Schema(description = "Request object for corpus data source registration")
public class CorpusRequest {
    
    @NotBlank(message = "Name is required")
    @Schema(description = "Name of the corpus data source", example = "Financial Regulations 2023")
    private String name;
    
    @NotBlank(message = "Description is required")
    @Schema(description = "Description of the corpus data source", example = "Latest financial compliance regulations")
    private String description;
    
    @NotBlank(message = "Endpoint URL is required")
    @Pattern(regexp = "^https://.*", message = "Endpoint must be a secure HTTPS URL")
    @Schema(description = "Secure endpoint URL for the corpus data source", example = "https://api.example.com/financial-data")
    private String endpointUrl;
    
    @NotNull(message = "Active status is required")
    @Schema(description = "Whether the corpus source is active", example = "true")
    private Boolean active;

    // Getters and setters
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
}
