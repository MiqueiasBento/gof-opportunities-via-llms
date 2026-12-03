import java.util.ArrayList;
import java.util.List;

public class C11 {
    static final class Painel {
        private int livres;
        void mostrar(int livres) {
            this.livres = livres;
        }
        int livres() {
            return livres;
        }
    }
    static final class ListaDeEspera {
        private final List<String> avisos = new ArrayList<>();
        void conferir(int livres) {
            if (livres > 0) avisos.add("Há vaga disponível");
        }
        int avisos() {
            return avisos.size();
        }
    }
    static final class Turma {
        private final int capacidade;
        private int inscritos;
        private final Painel painel;
        private final ListaDeEspera espera;
        Turma(int capacidade, Painel painel, ListaDeEspera espera) {
            if (capacidade < 1) throw new IllegalArgumentException();
            this.capacidade = capacidade;
            this.painel = painel;
            this.espera = espera;
            painel.mostrar(capacidade);
        }
        void matricular() {
            if (inscritos == capacidade) throw new IllegalStateException("Sem vaga");
            inscritos++;
            painel.mostrar(capacidade - inscritos);
            espera.conferir(capacidade - inscritos);
        }
        void cancelar() {
            if (inscritos == 0) throw new IllegalStateException("Turma vazia");
            inscritos--;
            painel.mostrar(capacidade - inscritos);
            espera.conferir(capacidade - inscritos);
        }
    }
    public static void main(String[] args) {
        Painel painel = new Painel();
        ListaDeEspera espera = new ListaDeEspera();
        Turma turma = new Turma(1, painel, espera);
        turma.matricular();
        turma.cancelar();
        System.out.println("Vagas: " + painel.livres());
        System.out.println("Avisos: " + espera.avisos());
    }
}
