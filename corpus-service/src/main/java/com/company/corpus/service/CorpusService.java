package com.company.corpus.service;

import com.company.corpus.dto.CorpusRequest;
import com.company.corpus.dto.CorpusResponse;

import java.util.List;

public interface CorpusService {
    CorpusResponse registerCorpus(CorpusRequest request);
    List<CorpusResponse> getAllCorpora();
    CorpusResponse getCorpusById(Long id);
    CorpusResponse updateCorpus(Long id, CorpusRequest request);
    void deleteCorpus(Long id);
}
