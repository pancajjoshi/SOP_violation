package com.company.corpus.controller;

import com.company.corpus.dto.CorpusRequest;
import com.company.corpus.dto.CorpusResponse;
import com.company.corpus.service.CorpusService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;
import java.util.List;

@RestController
@RequestMapping("/api/v1/corpus")
@Tag(name = "Corpus Integration", description = "API for managing external corpus data sources")
public class CorpusController {

    private final CorpusService corpusService;

    @Autowired
    public CorpusController(CorpusService corpusService) {
        this.corpusService = corpusService;
    }

    @PostMapping
    @Operation(summary = "Register a new corpus data source")
    public ResponseEntity<CorpusResponse> registerCorpus(
            @Parameter(description = "Corpus registration details") 
            @Valid @RequestBody CorpusRequest request) {
        CorpusResponse response = corpusService.registerCorpus(request);
        return ResponseEntity.ok(response);
    }

    @GetMapping
    @Operation(summary = "List all registered corpus data sources")
    public ResponseEntity<List<CorpusResponse>> listCorpora() {
        List<CorpusResponse> responses = corpusService.getAllCorpora();
        return ResponseEntity.ok(responses);
    }

    @GetMapping("/{id}")
    @Operation(summary = "Get details of a specific corpus data source")
    public ResponseEntity<CorpusResponse> getCorpusById(
            @Parameter(description = "Corpus ID") 
            @PathVariable Long id) {
        CorpusResponse response = corpusService.getCorpusById(id);
        return ResponseEntity.ok(response);
    }

    @PutMapping("/{id}")
    @Operation(summary = "Update an existing corpus data source")
    public ResponseEntity<CorpusResponse> updateCorpus(
            @Parameter(description = "Corpus ID") 
            @PathVariable Long id,
            @Parameter(description = "Updated corpus details") 
            @Valid @RequestBody CorpusRequest request) {
        CorpusResponse response = corpusService.updateCorpus(id, request);
        return ResponseEntity.ok(response);
    }

    @DeleteMapping("/{id}")
    @Operation(summary = "Delete a corpus data source")
    public ResponseEntity<Void> deleteCorpus(
            @Parameter(description = "Corpus ID") 
            @PathVariable Long id) {
        corpusService.deleteCorpus(id);
        return ResponseEntity.noContent().build();
    }
}
