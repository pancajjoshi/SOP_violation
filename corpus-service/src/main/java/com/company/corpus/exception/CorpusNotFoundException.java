package com.company.corpus.exception;

import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ResponseStatus;

@ResponseStatus(HttpStatus.NOT_FOUND)
public class CorpusNotFoundException extends RuntimeException {
    public CorpusNotFoundException(String message) {
        super(message);
    }
}
