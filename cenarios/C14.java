import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

public class C14 {
    static final class Calendario {
        private LocalDate data;
        void mover(LocalDate nova) {
            data = nova;
        }
        LocalDate data() {
            return data;
        }
    }
    static final class Correio {
        private final List<String> mensagens = new ArrayList<>();
        void avisar(String nome, LocalDate data) {
            mensagens.add(nome + ": " + data);
        }
        int enviadas() {
            return mensagens.size();
        }
    }
    static final class Compromisso {
        private final String nome;
        private LocalDate data;
        private final Calendario calendario;
        private final Correio correio;
        Compromisso(String nome, LocalDate data, Calendario calendario, Correio correio) {
            this.nome = nome;
            this.data = data;
            this.calendario = calendario;
            this.correio = correio;
            calendario.mover(data);
        }
        void remarcar(LocalDate nova) {
            if (nova.equals(data)) return;
            data = nova;
            calendario.mover(nova);
            correio.avisar(nome, nova);
        }
        LocalDate data() {
            return data;
        }
    }
    public static void main(String[] args) {
        Calendario calendario = new Calendario();
        Correio correio = new Correio();
        Compromisso reuniao = new Compromisso("Equipe", LocalDate.of(2026, 10, 1),
                calendario, correio);
        reuniao.remarcar(LocalDate.of(2026, 10, 2));
        reuniao.remarcar(LocalDate.of(2026, 10, 2));
        System.out.println(reuniao.data());
        System.out.println(calendario.data());
        System.out.println(correio.enviadas());
    }
}
