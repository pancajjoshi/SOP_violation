package com.company.corpus.service.impl;

import com.company.corpus.dto.CorpusRequest;
import com.company.corpus.dto.CorpusResponse;
import com.company.corpus.entity.Corpus;
import com.company.corpus.exception.CorpusNotFoundException;
import com.company.corpus.repository.CorpusRepository;
import com.company.corpus.service.CorpusService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.List;
import java.util.stream.Collectors;

@Service
public class CorpusServiceImpl implements CorpusService {
    
    private final CorpusRepository corpusRepository;
    
    @Autowired
    public CorpusServiceImpl(CorpusRepository corpusRepository) {
        this.corpusRepository = corpusRepository;
    }
    
    @Override
    public CorpusResponse registerCorpus(CorpusRequest request) {
        Corpus corpus = new Corpus();
        corpus.setName(request.getName());
        corpus.setDescription(request.getDescription());
        corpus.setEndpointUrl(request.getEndpointUrl());
        corpus.setActive(request.getActive());
        corpus.setCreatedAt(LocalDateTime.now());
        corpus.setUpdatedAt(LocalDateTime.now());
        
        Corpus savedCorpus = corpusRepository.save(corpus);
        return mapToResponse(savedCorpus);
    }
    
    @Override
    public List<CorpusResponse> getAllCorpora() {
        return corpusRepository.findAll().stream()
                .map(this::mapToResponse)
                .collect(Collectors.toList());
    }
    
    @Override
    public CorpusResponse getCorpusById(Long id) {
        Corpus corpus = corpusRepository.findById(id)
                .orElseThrow(() -> new CorpusNotFoundException("Corpus not found with id: " + id));
        return mapToResponse(corpus);
    }
    
    @Override
    public CorpusResponse updateCorpus(Long id, CorpusRequest request) {
        Corpus corpus = corpusRepository.findById(id)
                .orElseThrow(() -> new CorpusNotFoundException("Corpus not found with id: " + id));
        
        corpus.setName(request.getName());
        corpus.setDescription(request.getDescription());
        corpus.setEndpointUrl(request.getEndpointUrl());
        corpus.setActive(request.getActive());
        corpus.setUpdatedAt(LocalDateTime.now());
        
        Corpus updatedCorpus = corpusRepository.save(corpus);
        return mapToResponse(updatedCorpus);
    }
    
    @Override
    public void deleteCorpus(Long id) {
        if (!corpusRepository.existsById(id)) {
            throw new CorpusNotFoundException("Corpus not found with id: " + id);
        }
        corpusRepository.deleteById(id);
    }
    
    private CorpusResponse mapToResponse(Corpus corpus) {
        CorpusResponse response = new CorpusResponse();
        response.setId(corpus.getId());
        response.setName(corpus.getName());
        response.setDescription(corpus.getDescription());
        response.setEndpointUrl(corpus.getEndpointUrl());
        response.setActive(corpus.getActive());
        response.setCreatedAt(corpus.getCreatedAt());
        response.setUpdatedAt(corpus.getUpdatedAt());
        return response;
    }
}
