package com.company.corpus.repository;

import com.company.corpus.entity.Corpus;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface CorpusRepository extends JpaRepository<Corpus, Long> {
}
